import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from pyprojroot import here
from ruamel.yaml import YAML


REQUIRED_SECTIONS = (
    "blomster",
    "cache",
    "jupyterbook",
    "experiments",
    "grids",
    "datasets",
    "diagnostics",
    "notebooks",
)
EXPERIMENT_GROUPS = ("test", "control")


def load_yaml(path):
    yaml = YAML(typ="rt")
    yaml.preserve_quotes = True
    with path.open("r", encoding="utf-8") as stream:
        return yaml, yaml.load(stream)


def validate_recipe(cfg):
    if not isinstance(cfg, dict):
        raise ValueError("The recipe must contain a YAML mapping")

    missing = [section for section in REQUIRED_SECTIONS if section not in cfg]
    if missing:
        raise ValueError(
            "Missing required recipe section(s): " + ", ".join(missing)
        )

    notebooks = cfg["notebooks"]
    if not isinstance(notebooks, dict):
        raise ValueError("'notebooks' must be a mapping")
    if "root" not in notebooks or not isinstance(notebooks["root"], str):
        raise ValueError("'notebooks.root' must be a string")
    if not isinstance(notebooks.get("chapters"), list):
        raise ValueError("'notebooks.chapters' must be a list")

    experiments = cfg["experiments"]
    grids = cfg["grids"]
    if not isinstance(experiments, dict):
        raise ValueError("'experiments' has no experiments")
    if not isinstance(grids, dict):
        raise ValueError("'grids' has no values")

    if "test" not in experiments:
        raise ValueError("Missing required experiment group 'test'")
    if not isinstance(experiments["test"], dict):
        raise ValueError("Experiment group 'test' must have at least one experiment")
    if not experiments["test"]:
        raise ValueError(
            "Experiment group 'test' must contain at least one experiment"
        )

    for group in EXPERIMENT_GROUPS:
        if group not in experiments:
            continue
        if not isinstance(experiments[group], dict):
            raise ValueError(f"Experiment group '{group}' has no experiments")

        for caseid, experiment in experiments[group].items():
            label = f"{group}/{caseid}"
            if not isinstance(experiment, dict):
                raise ValueError(f"Experiment '{label}' has no values")

            missing_fields = [
                field
                for field in ("input_root", "grid_label", "year_start", "year_end")
                if field not in experiment
            ]
            if missing_fields:
                raise ValueError(
                    f"Experiment '{label}' is missing: " + ", ".join(missing_fields)
                )

            grid_label = experiment["grid_label"]
            if grid_label not in grids:
                raise ValueError(
                    f"Experiment '{label}' references unknown grid '{grid_label}'"
                )

            try:
                year_start = int(experiment["year_start"])
                year_end = int(experiment["year_end"])
            except (TypeError, ValueError):
                raise ValueError(
                    f"Experiment '{label}' must have integer year_start/year_end"
                ) from None

            if year_start > year_end:
                raise ValueError(
                    f"Experiment '{label}' has year_start after year_end"
                )


def atomic_dump_yaml(yaml, path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = None
    try:
        with NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=path.parent,
            prefix=f".{path.name}.",
            suffix=".tmp",
            delete=False,
        ) as stream:
            yaml.dump(data, stream)
            stream.flush()
            os.fsync(stream.fileno())
            temporary_path = Path(stream.name)
        temporary_path.replace(path)
    finally:
        if temporary_path is not None and temporary_path.exists():
            temporary_path.unlink()


def configure(root_path):
    yaml, cfg = load_yaml(root_path / "recipe.yml")
    validate_recipe(cfg)

    toc = {
        "format": "jb-book",
        "root": cfg["notebooks"]["root"],
        "chapters": cfg["notebooks"]["chapters"],
    }
    atomic_dump_yaml(yaml, root_path / "notebooks" / "_toc.yml", toc)

    diagnostics = {
        section: cfg[section]
        for section in (
            "blomster",
            "cache",
            "jupyterbook",
            "experiments",
            "grids",
            "datasets",
            "diagnostics",
        )
    }
    atomic_dump_yaml(
        yaml,
        root_path / "notebooks" / "diagnostics.yml",
        diagnostics,
    )


if __name__ == "__main__":
    configure(Path(here()))
