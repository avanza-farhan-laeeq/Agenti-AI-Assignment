from pydantic import ValidationError


def validate_with_retry(
    schema,
    data,
):
    try:
        return schema.model_validate(data)

    except ValidationError as e:
        raise ValueError(
            f"Schema validation failed:\\n{str(e)}"
        )