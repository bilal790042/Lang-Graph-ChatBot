import sqlite3
from dotenv import load_dotenv
from langgraph.graph import StateGraph, END, START
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langgraph.graph.message import add_messages
from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.sqlite import SqliteSaver

load_dotenv()

# for chat bot i need a graph which will have a node and edges from start to main node then to end


# for graph i need a state
class Graph_state(TypedDict):
    # in state of graph i need to add and have messages btw users and ai thing
    messages: Annotated[list[BaseMessage], add_messages]
    # now i have a state of graph with ability to add message to a list with add_message function
    chat_name: str

graph = StateGraph(Graph_state)

# need an llm and then to add nodes and edges to the graph
llm = HuggingFaceEndpoint(
    repo_id="MiniMaxAI/MiniMax-M2.1",
    provider="novita",
    task="text-generation",
    max_new_tokens=512,
)

model = ChatHuggingFace(llm = llm)
# now i have my model need to add edges and node to graph but i need a function for it before it
def chat_node(state: Graph_state):
    # here i need to extract the messages item and send it to llm
    if not state.get('chat_name'):
        message_first = state['messages'][-1].content[:30]
        state['chat_name'] = f'Chat about: {message_first}'
    
    response = model.invoke(state['messages'])
    return {'messages': [response], 'chat_name': state['chat_name']}

graph.add_node('chat_node', chat_node)
graph.add_edge(START, 'chat_node')
graph.add_edge('chat_node', END)

# i need a checkpointer for memory saving
conn =sqlite3.connect(database='chatbot.db', check_same_thread=False)
checkpointer = SqliteSaver(conn=conn)

chatbot = graph.compile(checkpointer=checkpointer)

# print(chatbot.get_state(cofig = {'configurable': thread }))

CONFIG = {'configurable': {'thread_id': 'thread-1'}}
res = chatbot.invoke(
    {'messages': [HumanMessage(content='is it important to fishes also')]},
    config = CONFIG, 
)
print(res)

def retrive_all_threads():
    all_threads = set()
    # list = checkpointer.list(None)
    for checkpoint in checkpointer.list(None):
        all_threads.add(checkpoint.config['configurable']['thread_id'])

    return list(all_threads)