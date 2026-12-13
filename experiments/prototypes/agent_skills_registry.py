"""Experimental Agent Skills registry: integrity, routing and progressive disclosure."""
from __future__ import annotations
import argparse, hashlib, json, re, sys
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any, Mapping, Sequence

ROOT = Path(__file__).resolve().parents[2]
BLOCKED = {"NEEDS_CLARIFICATION", "OUT_OF_TAXONOMY", "BLOCKED_POLICY"}
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
HASH_RE = re.compile(r"^[a-f0-9]{64}$")


class SkillRegistryError(ValueError):
    """Invalid skill metadata, path, or content."""


@dataclass(frozen=True)
class Skill:
    name: str
    description: str
    path: str
    version: str
    category: str
    domain_ids: tuple[str, ...]
    tags: tuple[str, ...]
    input_modalities: tuple[str, ...]
    output_modalities: tuple[str, ...]
    required_model_capabilities: tuple[str, ...]
    required_host_capabilities: tuple[str, ...]
    risk_level: str
    sha256: str
    human_review_required: bool


@dataclass(frozen=True)
class LoadedSkill:
    metadata: Skill
    content: str


@dataclass(frozen=True)
class SkillBundle:
    status: str
    skills: tuple[LoadedSkill, ...]
    omitted_names: tuple[str, ...]
    total_characters: int
    max_characters: int
    manifest_sha256: str


def _frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---\n"):
        raise SkillRegistryError("SKILL.md must start with YAML frontmatter")
    lines = text.splitlines()
    try:
        end = lines.index("---", 1)
    except ValueError as exc:
        raise SkillRegistryError("frontmatter is not closed") from exc
    fields: dict[str, str] = {}
    for line in lines[1:end]:
        if not line.strip():
            continue
        if ":" not in line:
            raise SkillRegistryError(f"invalid frontmatter line: {line!r}")
        key, value = line.split(":", 1)
        key, value = key.strip(), value.strip()
        if key not in {"name", "description"} or key in fields or not value:
            raise SkillRegistryError(f"unsupported, duplicate, or empty field: {key}")
        if key == "description":
            try:
                value = json.loads(value)
            except json.JSONDecodeError as exc:
                raise SkillRegistryError("description must be a quoted scalar") from exc
        fields[key] = value
    if set(fields) != {"name", "description"}:
        raise SkillRegistryError("frontmatter requires name and description")
    return fields


class AgentSkillRegistry:
    def __init__(self, repo_root: str | Path = ROOT):
        self.repo_root = Path(repo_root).resolve()
        self.skills_root = self.repo_root / ".agents" / "skills"
        self.manifest_path = self.skills_root / "registry.json"
        self.taxonomy_path = self.repo_root / "experiments" / "prototypes" / "domain_taxonomy.json"
        try:
            raw = self.manifest_path.read_bytes()
            self.manifest = json.loads(raw.decode("utf-8"))
            taxonomy = json.loads(self.taxonomy_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise SkillRegistryError(f"cannot read manifest or taxonomy: {exc}") from exc
        self.manifest_sha256 = hashlib.sha256(raw).hexdigest()
        if self.manifest.get("schema_version") != "1.0.0" or self.manifest.get("registry_status") != "EXPERIMENTAL_SEED":
            raise SkillRegistryError("unsupported or promoted registry")
        if self.manifest.get("repository_license_status") != "UNDECLARED":
            raise SkillRegistryError("repository license must not be presumed")
        if taxonomy.get("version") != (self.manifest.get("taxonomy") or {}).get("version"):
            raise SkillRegistryError("taxonomy version mismatch")
        self.domain_ids = {str(x.get("domain_id")) for x in taxonomy.get("domains", []) if isinstance(x, Mapping) and x.get("domain_id")}
        raw_skills = self.manifest.get("skills")
        if not isinstance(raw_skills, list) or self.manifest.get("skill_count") != len(raw_skills):
            raise SkillRegistryError("skill_count does not match skills array")
        self.skills: dict[str, Skill] = {}
        for item in raw_skills:
            skill = self._parse(item)
            if skill.name in self.skills:
                raise SkillRegistryError(f"duplicate skill {skill.name}")
            self.skills[skill.name] = skill

    def _parse(self, raw: Mapping[str, Any]) -> Skill:
        name = str(raw.get("name", ""))
        if not NAME_RE.fullmatch(name) or len(name) > 64:
            raise SkillRegistryError(f"invalid name {name!r}")
        path = PurePosixPath(str(raw.get("path", "")))
        if path.is_absolute() or ".." in path.parts or path.parts != (name, "SKILL.md"):
            raise SkillRegistryError(f"unsafe path for {name}")
        if not re.fullmatch(r"\d+\.\d+\.\d+", str(raw.get("version", ""))):
            raise SkillRegistryError(f"invalid version for {name}")
        description = str(raw.get("description", ""))
        domains, tags = tuple(raw.get("domain_ids", [])), tuple(raw.get("tags", []))
        if not description or len(description) > 1024 or not domains or len(domains) != len(set(domains)) or set(domains)-self.domain_ids:
            raise SkillRegistryError(f"invalid description/domains for {name}")
        if not tags or len(tags) != len(set(tags)):
            raise SkillRegistryError(f"invalid tags for {name}")
        arrays = {}
        for field in ("input_modalities","output_modalities","required_model_capabilities","required_host_capabilities"):
            value = raw.get(field)
            if not isinstance(value,list) or not value or len(value)!=len(set(value)):
                raise SkillRegistryError(f"invalid {field} for {name}")
            arrays[field] = tuple(str(x) for x in value)
        risk, digest = str(raw.get("risk_level","")), str(raw.get("sha256",""))
        if risk not in {"low","medium","high","critical"} or not HASH_RE.fullmatch(digest):
            raise SkillRegistryError(f"invalid risk/hash for {name}")
        if raw.get("lifecycle_status")!="EXPERIMENTAL_SEED" or raw.get("capability_requirements_are_permissions") is not False:
            raise SkillRegistryError(f"unsafe lifecycle/permission metadata for {name}")
        return Skill(name,description,str(path),str(raw["version"]),str(raw.get("category","")),domains,tags,
                     arrays["input_modalities"],arrays["output_modalities"],arrays["required_model_capabilities"],
                     arrays["required_host_capabilities"],risk,digest,bool(raw.get("human_review_required",False)))

    def _safe_path(self, skill: Skill) -> Path:
        path=self.skills_root.joinpath(*PurePosixPath(skill.path).parts)
        try:
            path.resolve(strict=True).relative_to(self.skills_root.resolve())
        except (OSError,ValueError) as exc:
            raise SkillRegistryError(f"missing or escaped path: {skill.name}") from exc
        current=path
        while current!=self.skills_root:
            if current.is_symlink():
                raise SkillRegistryError(f"symlink not allowed: {skill.name}")
            current=current.parent
        if not path.is_file():
            raise SkillRegistryError(f"not a regular file: {skill.name}")
        return path

    def load_skill(self,name:str)->LoadedSkill:
        if name not in self.skills:
            raise SkillRegistryError(f"unknown skill: {name}")
        skill=self.skills[name]
        data=self._safe_path(skill).read_bytes()
        if hashlib.sha256(data).hexdigest()!=skill.sha256:
            raise SkillRegistryError(f"SHA-256 mismatch: {name}")
        try:
            text=data.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise SkillRegistryError(f"invalid UTF-8: {name}") from exc
        fm=_frontmatter(text)
        if fm["name"]!=name or fm["description"]!=skill.description:
            raise SkillRegistryError(f"frontmatter mismatch: {name}")
        for heading in ("## Objective","## Workflow","## Deliverable","## Validation","## Safety and authority boundaries"):
            if heading not in text:
                raise SkillRegistryError(f"missing section {heading}: {name}")
        return LoadedSkill(skill,text)

    def list_skills(self)->tuple[Skill,...]:
        return tuple(self.skills[n] for n in sorted(self.skills))

    def discover(self,domain_ids:Sequence[str]=(),tags:Sequence[str]=(),available_model_capabilities:Sequence[str]|None=None,
                 limit:int=8,resolution_status:str="RESOLVED",allow_provisional:bool=False)->tuple[Skill,...]:
        status=resolution_status.upper()
        if status in BLOCKED or (status=="PROVISIONAL" and not allow_provisional):
            return ()
        if limit<1:
            raise SkillRegistryError("limit must be positive")
        if set(domain_ids)-self.domain_ids:
            raise SkillRegistryError("unknown DISS domain")
        df,tf=set(domain_ids),set(tags)
        caps=set(available_model_capabilities) if available_model_capabilities is not None else None
        matches=[]
        for skill in self.skills.values():
            d,t=len(df.intersection(skill.domain_ids)),len(tf.intersection(skill.tags))
            if (df and not d) or (tf and not t):
                continue
            if caps is not None and not set(skill.required_model_capabilities).issubset(caps):
                continue
            matches.append((-d,-t,skill.name,skill))
        matches.sort()
        return tuple(x[3] for x in matches[:limit])

    def build_bundle(self,names:Sequence[str],max_characters:int=24000)->SkillBundle:
        if max_characters<1:
            raise SkillRegistryError("max_characters must be positive")
        selected,omitted,total=[],[],0
        for name in dict.fromkeys(names):
            item=self.load_skill(name)
            size=len(item.content)
            if total+size>max_characters:
                omitted.append(name)
            else:
                selected.append(item);total+=size
        status="READY" if selected and not omitted else "BUDGET_LIMITED" if omitted else "EMPTY"
        return SkillBundle(status,tuple(selected),tuple(omitted),total,max_characters,self.manifest_sha256)

    def validate(self)->dict[str,Any]:
        if len(self.skills)!=50:
            raise SkillRegistryError(f"expected 50 skills, got {len(self.skills)}")
        expected={f"{name}/SKILL.md" for name in self.skills}
        actual={x.relative_to(self.skills_root).as_posix() for x in self.skills_root.glob("*/SKILL.md")}
        if expected!=actual:
            raise SkillRegistryError(f"directory mismatch: missing={sorted(expected-actual)}, unexpected={sorted(actual-expected)}")
        loaded=[self.load_skill(n) for n in sorted(self.skills)]
        return {"status":"PASS","skill_count":len(loaded),"domain_count":len(self.domain_ids),
                "manifest_sha256":self.manifest_sha256,"skill_characters":sum(len(x.content) for x in loaded),
                "risk_levels":{r:sum(x.metadata.risk_level==r for x in loaded) for r in ("low","medium","high","critical")}}


def main(argv:Sequence[str]|None=None)->int:
    parser=argparse.ArgumentParser(description="Validate and discover IA Roadmap Agent Skills")
    parser.add_argument("--validate",action="store_true")
    parser.add_argument("--list",action="store_true")
    parser.add_argument("--domain",action="append",default=[])
    parser.add_argument("--tag",action="append",default=[])
    parser.add_argument("--capability",action="append",default=None)
    parser.add_argument("--limit",type=int,default=8)
    args=parser.parse_args(argv)
    try:
        registry=AgentSkillRegistry()
        if args.validate:
            print(json.dumps(registry.validate(),ensure_ascii=False,indent=2))
        elif args.list:
            print(json.dumps([x.__dict__ for x in registry.list_skills()],ensure_ascii=False,indent=2))
        elif args.domain or args.tag:
            print(json.dumps([x.__dict__ for x in registry.discover(args.domain,args.tag,args.capability,args.limit)],ensure_ascii=False,indent=2))
        else:
            parser.print_help()
        return 0
    except SkillRegistryError as exc:
        print(f"VALIDATION_ERROR: {exc}",file=sys.stderr)
        return 2


if __name__=="__main__":
    raise SystemExit(main())
