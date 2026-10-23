"""Leitura e validação do arquivo de configuração."""

from dataclasses import dataclass


class ConfigError(Exception):
    """Erro de configuração, com mensagem clara para o usuário."""


@dataclass(frozen=True)
class Config:
    """Configuração já validada."""

    width: int
    height: int
    entry: tuple[int, int]
    exit_: tuple[int, int]
    output_file: str
    perfect: bool
    seed: int | None = None


REQUIRED = ("WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT")


def read_pairs(path: str) -> dict[str, str]:
    """Etapa 1 (sintaxe): arquivo -> {CHAVE: valor em texto}."""
    pairs: dict[str, str] = {}
    try:
        with open(path, encoding="utf-8") as file:
            for number, raw in enumerate(file, start=1):
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue
                key, sep, value = line.partition("=")
                if not sep:
                    raise ConfigError(f"line {number}: expected KEY=VALUE")
                key = key.strip().upper()
                value = value.strip()
                if not key:
                    raise ConfigError(f"line {number}: expected KEY")
                if key in pairs:
                    raise ConfigError(f"line {number}: key already exists")
                pairs[key] = value
    except OSError as error:
        raise ConfigError(f"cannot read '{path}': {error.strerror}") from error
    except UnicodeDecodeError as error:
        raise ConfigError(f"'{path}' is not a valid text file") from error
    return pairs


MAX_SIZE = 500


def _to_int(key: str, text: str) -> int:
    """Converte texto em inteiro, ou levanta ConfigError claro."""
    try:
        return int(text)
    except ValueError:
        raise ConfigError(f"{key}: '{text}' is not an integer") from None


def _to_point(key: str, text: str) -> tuple[int, int]:
    """Converte 'x,y' em (x, y)."""
    parts = text.split(",")
    if len(parts) != 2:
        raise ConfigError(f"{key}: expected 'x,y', got '{text}'")
    return _to_int(key, parts[0]), _to_int(key, parts[1])


def _to_bool(key: str, text: str) -> bool:
    """Aceita True/False (qualquer capitalização)."""
    lowered = text.lower()
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    raise ConfigError(f"{key}: expected True or False, got '{text}'")


def build_config(pairs: dict[str, str]) -> Config:
    """Etapa 2 (semântica): textos -> Config validada."""
    missing = [key for key in REQUIRED if key not in pairs]
    if missing:
        raise ConfigError("missing key(s): " + ", ".join(missing))
    width = _to_int("WIDTH", pairs["WIDTH"])
    height = _to_int("HEIGHT", pairs["HEIGHT"])
    for name, size in (("WIDTH", width), ("HEIGHT", height)):
        if not 1 <= size <= MAX_SIZE:
            raise ConfigError(f"{name} must be between 1 and {MAX_SIZE}")
    entry = _to_point("ENTRY", pairs["ENTRY"])
    exit_ = _to_point("EXIT", pairs["EXIT"])
    for name, (x, y) in (("ENTRY", entry), ("EXIT", exit_)):
        if not (0 <= x < width and 0 <= y < height):
            raise ConfigError(
                f"{name} {x},{y} is outside the {width}x{height} maze"
            )
    if entry == exit_:
        raise ConfigError("ENTRY and EXIT must be different")
    if not pairs["OUTPUT_FILE"]:
        raise ConfigError("OUTPUT_FILE must not be empty")
    seed = _to_int("SEED", pairs["SEED"]) if "SEED" in pairs else None
    return Config(
        width=width,
        height=height,
        entry=entry,
        exit_=exit_,
        output_file=pairs["OUTPUT_FILE"],
        perfect=_to_bool("PERFECT", pairs["PERFECT"]),
        seed=seed,
    )


def load_config(path: str) -> Config:
    """Lê e valida um arquivo de configuração."""
    return build_config(read_pairs(path))
