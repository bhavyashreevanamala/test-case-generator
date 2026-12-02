from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator
from typing_extensions import Annotated

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Category = Literal["Positive", "Negative", "Edge"]
Priority = Literal["High", "Medium", "Low"]


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Plan(Record):
    feature: Text
    conditions: list[Text]
    categories: list[Category]
    assumptions: list[Text]
    clarification: str


class Case(Record):
    id: Annotated[str, Field(pattern=r"^TC-[0-9]{2,}$")]
    category: Category
    title: Text
    preconditions: Text
    steps: Text
    test_data: Text
    expected_result: Text
    priority: Priority


class Suite(Record):
    cases: list[Case]

    @model_validator(mode="after")
    def unique_cases(self):
        for field in ("id", "title"):
            values = [getattr(case, field).casefold() for case in self.cases]
            if len(values) != len(set(values)):
                raise ValueError(f"Each case needs a unique {field}.")
        return self
