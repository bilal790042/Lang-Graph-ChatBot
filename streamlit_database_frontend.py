import streamlit as st
from chatbot_backend_with_db import chatbot, retrive_all_threads
from langchain_core.messages import HumanMessage
import uuid

# ************************  Utility Function for random thread id  ****************************
def generate_thread_id():
    return uuid.uuid4()
    
def reset_chat():
    new_thread_id = generate_thread_id()
    st.session_state['thread_id'] = new_thread_id
    add_thread(st.session_state['thread_id'])
    st.session_state['message_history'] = []


def add_thread(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)


# the now task is to load the conversation histroy associated with the tread id button

def load_converastion(thread_id):
    state = chatbot.get_state(config = {'configurable': {'thread_id': thread_id }})
    return state.values.get('messages', [])



# ***********************  Session Setup *************************

if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

# adding thread_id to the session_state
if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()

if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads'] = retrive_all_threads() 

add_thread(st.session_state['thread_id'])


# ************************  Side Bar UI  ****************************
st.sidebar.title('Chatbot')
if st.sidebar.button('New Chat'):
    reset_chat()

st.sidebar.header('My Conversations')
# to display all threads we need to loop over it

for thread_id in st.session_state['chat_threads'][::-1]:
    if st.sidebar.button(str(thread_id)):
        st.session_state['thread_id'] = thread_id
        messages = load_converastion(thread_id)

        temp_messages = []
        for msg in messages:
            if isinstance(msg, HumanMessage):
                role = 'user'
            else:
                role ='assistant'
            temp_messages.append({'role': role, 'content': msg.content})
        st.session_state['message_history'] = temp_messages


# ************************  Main UI  ****************************
st.title('ChatBot')

user_input = st.chat_input('Type here: ')

# for loading conversation history
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])


if user_input:
    st.session_state['message_history'].append({'role': 'user', 'content': user_input})
    with st.chat_message('user'):
        st.text(user_input)

    # for invoke function we need an initial state which would be a human message
    # also need a thread it for session and checkpointer
    
    # so here instead of simple invoke need to do streaming for straming first conver it to stream function then it need 3 things
    # one is initial state then config and then a message things for langgraph

    CONFIG = {'configurable': {'thread_id': st.session_state['thread_id']}}
    initial_state = {'messages': [HumanMessage(content=user_input)]}
    # response = chatbot.stream(initial_state, config = CONFIG, stream_mode='messages')
    # # response = chatbot.invoke({'messages': [HumanMessage(content=user_input)]}, config= CONFIG)
    # # now i have response from the llm need to extract the last messsage form it then send it to the user
    # ai_message = response['messages'][-1].content
    with st.chat_message('assistant'):
        ai_message = st.write_stream(
            # this stream method give us 2 things meta data and chunks of messages
            message_chunk.content for message_chunk, metadata in chatbot.stream(
                initial_state, config=CONFIG,
                stream_mode='messages'
            )
        )

    st.session_state['message_history'].append({'role': 'assistant', 'content': ai_message})
    