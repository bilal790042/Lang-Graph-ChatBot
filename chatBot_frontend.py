import streamlit as st
from chat_bot_backend import chatbot
from langchain_core.messages import HumanMessage


st.title('ChatBot')

user_input = st.chat_input('Type here: ')

if 'message_history' not in st.session_state:
    st.session_state['message_hitory'] = []

# for loading conversation history
for message in st.session_state['message_hitory']:
    with st.chat_message(message['role']):
        st.text(message['content'])


if user_input:
    st.session_state['message_hitory'].append({'role': 'user', 'content': user_input})
    with st.chat_message('user'):
        st.text(user_input)

    # for invoke function we need an initial state which would be a human message
    # also need a thread it for session and checkpointer
    
    CONFIG = {'configurable': {'thread_id': 'thread-1'}}
    response = chatbot.invoke({'messages': [HumanMessage(content=user_input)]}, config= CONFIG)
    # now i have response from the llm need to extract the last messsage form it then send it to the user
    ai_message = response['messages'][-1].content
    st.session_state['message_hitory'].append({'role': 'assistant', 'content': ai_message})
    with st.chat_message('assistant'):
        st.text(ai_message)