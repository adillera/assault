from ..config.schema import ExperienceRequest


def split_to_chunks(text: str) -> list[str]:
    chunks = text.split(".")

    return [chunk.strip() for chunk in chunks if chunk.strip()]


def experience_chunker(experience: ExperienceRequest) -> list[str]:
    return split_to_chunks(experience.content)
