
from semantic_kernel.functions.kernel_function_decorator import kernel_function
from typing import Annotated

class SimplePlugin:
    @kernel_function(name="get_time", description="Gets the current time")
    def get_time(self) -> str:
        return "10:00 AM"
