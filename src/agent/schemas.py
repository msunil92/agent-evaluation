from pydantic import BaseModel, Field

class Answer(BaseModel):
    answer: str = Field(description="The answer that is needed for user question")
    conversation: bool = Field(description="This is the indicator to know if the conversation " \
    "should continue or not. If the agent has made the decession to refund this should be false" \
    "if the conversation should continue this should be true", default=True)


class PurchaseItem(BaseModel):
    name: str = Field(description="The name of the item that the user purchased")