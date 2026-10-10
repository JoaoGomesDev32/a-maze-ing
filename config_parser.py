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
                key = key.strip()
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
