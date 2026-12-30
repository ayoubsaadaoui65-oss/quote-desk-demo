from pydantic import BaseModel, Field
from typing import Literal

class QuoteRequest(BaseModel):
    """A shipping quote request, extracted from a customer's message."""

    origin:str | None = Field(
        default=None,
        description="Our exact spelling of the origin port, only if it clearly matches a port on the list. Null otherwise.",
    )
    destination: str | None = Field(
        default=None, 
        description="Our exact spelling of the destination port, only if it clearly matches a port on the list. Null otherwise.",               
        )
    origin_text: str | None = Field(
        default=None, 
        description="The origin exactly as the customer wrote it. Null if not stated.",
    )
    destination_text: str | None = Field(
        default=None,
        description="The destination exactly as the customer wrote it. Null if not stated.",
    )
    cargo: str | None = Field(
        default=None,
        description="What is being shipped, in the customer's words. Null if not stated",
    )
    container_size: Literal["20ft", "40ft", "40ft HC"] | None = Field(
        default=None, 
        description="Our container size, only if it clearly matches 20ft, 40ft or 40ft HC. Null otherwise.",
    )
    container_size_text: str | None = Field(
        default=None,
        description="The container size exactly as the customer wrote it. Null if not stated.",
    )
    cargo_type: Literal["general", "refrigerated", "dangerous"] | None = Field(
        default=None, 
        description=(
            "Frozen or chilled food is refrigerated. Batteries, chemicals, paint, "
            "aerosols or perfume are dangerous. Plain goods like garments or "
            "furniture are general. Null if unsure."
        ),
    )
    quantity: int | None = Field(
        default=None,
        description="Number of containers. Null if not stated.",
    )
    ready_date: str | None = Field(
        default=None,
        description="Date the cargo is ready to load at the origin, as YYYY-MM-DD. Null if not stated or unclear.",
    )
    arrive_by: str | None = Field(
        default=None,
        description="Date the customer needs it to arrive, as YYYY-MM-DD. Null if not stated.",
    )