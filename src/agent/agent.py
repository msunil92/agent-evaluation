from agent.model import model
from agent.tools import (
    calculate_right_refund,
    check_current_date,
    get_user_purchase_history,
    issue_refund_ticket,
)
from langchain.agents import create_agent
from agent.prompts import agent_system_prompt
from agent.schemas import Answer
from langgraph.checkpoint.memory import InMemorySaver
from langchain.messages import HumanMessage
from uuid import uuid4

agent = create_agent(
    model=model,
    system_prompt=agent_system_prompt,
    tools=[calculate_right_refund,get_user_purchase_history,issue_refund_ticket,check_current_date],
    checkpointer=InMemorySaver()
)

# The agent converses in plain text. Structured output is extracted in a separate
# call with no tools bound: using response_format on the agent forces a tool call
# every turn, which Groq rejects when the model replies in text.
structured_llm = model.with_structured_output(Answer)

def ask_agent(question, config) -> Answer:
    response = agent.invoke({"messages": question}, config=config)
    reply = response["messages"][-1].content
    return structured_llm.invoke(
        "Convert the following support agent reply into the required format. "
        "Set conversation to true if the agent is still asking the customer something.\n\n"
        f"Reply:\n{reply}"
    )

def run_conversation():
    config = {"configurable": {"thread_id": str(uuid4())}}

    text = "I would like to request a refund"
    print(text)
    
    question = HumanMessage(content=text)
    conversation = True

    while conversation:

        structured_response = ask_agent(question, config)

        print(structured_response.answer)

        conversation = structured_response.conversation

        if conversation:
            user_input = input("reply: \n")
            question = HumanMessage(content=user_input)

    print("the job is done!")
