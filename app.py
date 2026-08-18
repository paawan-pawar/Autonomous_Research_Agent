# app.py
import streamlit as st
import time
from agent import autonomous_agent, reflect_and_improve
import threading
import queue

# Page configuration
st.set_page_config(
    page_title="Autonomous Research Agent",
    page_icon="🤖",
    layout="wide"
)

# Custom CSS for better UI
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: 700;
        color: #1E88E5;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.5rem;
        font-weight: 500;
        color: #424242;
        margin-bottom: 2rem;
    }
    .iteration-box {
        background-color: #f0f2f6;
        border-radius: 10px;
        padding: 20px;
        margin: 10px 0;
        border-left: 5px solid #1E88E5;
    }
    .goal-text {
        font-size: 1.2rem;
        font-weight: 500;
        color: #1E88E5;
    }
    .result-text {
        background-color: #ffffff;
        border-radius: 5px;
        padding: 15px;
        border: 1px solid #e0e0e0;
    }
    .improved-goal {
        background-color: #e8f5e8;
        border-radius: 5px;
        padding: 15px;
        border-left: 5px solid #4CAF50;
    }
    .stButton>button {
        width: 100%;
        height: 3rem;
        font-size: 1.2rem;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'research_started' not in st.session_state:
    st.session_state.research_started = False
if 'research_complete' not in st.session_state:
    st.session_state.research_complete = False
if 'current_iteration' not in st.session_state:
    st.session_state.current_iteration = 0
if 'max_iterations' not in st.session_state:
    st.session_state.max_iterations = 3
if 'iterations_data' not in st.session_state:
    st.session_state.iterations_data = []

# Header
st.markdown('<p class="main-header">🤖 Autonomous Research Agent</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Powered by LangChain + Ollama + DuckDuckGo</p>', unsafe_allow_html=True)

# Sidebar configuration
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/robot.png", width=80)
    st.title("⚙️ Configuration")
    
    st.session_state.max_iterations = st.slider(
        "Maximum Iterations",
        min_value=1,
        max_value=5,
        value=3,
        help="Number of refinement cycles"
    )
    
    st.markdown("---")
    st.markdown("### 📊 Status")
    
    if st.session_state.research_started:
        if st.session_state.research_complete:
            st.success("✅ Research Complete")
        else:
            st.info(f"🔄 Iteration {st.session_state.current_iteration}/{st.session_state.max_iterations}")
    else:
        st.warning("⏸️ Ready to start")
    
    st.markdown("---")
    st.markdown("### 🛠️ Tools Used")
    st.markdown("- 🔍 DuckDuckGo Search")
    st.markdown("- 🧠 Ollama (Llama3)")
    st.markdown("- 🔄 Reflection Loop")
    
    st.markdown("---")
    st.markdown("### 📝 About")
    st.markdown("""
    This autonomous agent:
    1. Searches the web for information
    2. Reflects on the results
    3. Improves its goal iteratively
    4. Delivers comprehensive research
    """)

# Main content area
col1, col2 = st.columns([2, 1])

with col1:
    # Research input
    research_goal = st.text_area(
        "🎯 Enter your research goal:",
        placeholder="e.g., 'What are the latest developments in quantum computing?'",
        height=100,
        disabled=st.session_state.research_started
    )

with col2:
    st.markdown("### 💡 Example Goals")
    example_goals = [
        "Latest breakthroughs in AI healthcare",
        "Climate change solutions 2024",
        "Electric vehicle battery technology",
        "Space exploration missions",
        "Renewable energy innovations"
    ]
    
    for goal in example_goals:
        if st.button(f"📌 {goal}", key=goal, use_container_width=True):
            research_goal = goal
            st.rerun()

# Control buttons
col1, col2, col3 = st.columns(3)

with col1:
    if st.button("🚀 Start Research", 
                 type="primary", 
                 disabled=st.session_state.research_started or not research_goal,
                 use_container_width=True):
        st.session_state.research_started = True
        st.session_state.research_complete = False
        st.session_state.current_iteration = 0
        st.session_state.iterations_data = []
        st.session_state.messages = []
        st.rerun()

with col2:
    if st.button("🔄 Reset", 
                 type="secondary",
                 use_container_width=True):
        for key in ['research_started', 'research_complete', 'current_iteration', 
                   'iterations_data', 'messages']:
            if key in st.session_state:
                if key == 'research_started' or key == 'research_complete':
                    st.session_state[key] = False
                elif key == 'current_iteration':
                    st.session_state[key] = 0
                else:
                    st.session_state[key] = []
        st.rerun()

with col3:
    if st.session_state.research_complete:
        if st.button("📥 Download Results", use_container_width=True):
            # Create download text
            result_text = f"Research Goal: {research_goal}\n\n"
            result_text += "="*50 + "\n\n"
            
            for i, data in enumerate(st.session_state.iterations_data, 1):
                result_text += f"ITERATION {i}\n"
                result_text += f"Goal: {data['goal']}\n"
                result_text += f"Result: {data['result']}\n"
                if data.get('improved_goal'):
                    result_text += f"Improved Goal: {data['improved_goal']}\n"
                result_text += "-"*30 + "\n\n"
            
            if st.session_state.messages:
                result_text += "FINAL OUTPUT:\n"
                result_text += st.session_state.messages[-1]['content']
            
            st.download_button(
                label="📄 Save as TXT",
                data=result_text,
                file_name="research_results.txt",
                mime="text/plain",
                use_container_width=True
            )

# Progress bar
if st.session_state.research_started and not st.session_state.research_complete:
    progress = st.session_state.current_iteration / st.session_state.max_iterations
    st.progress(progress, text=f"Iteration {st.session_state.current_iteration + 1}/{st.session_state.max_iterations}")

# Research execution
if st.session_state.research_started and not st.session_state.research_complete and research_goal:
    with st.spinner("🤔 Agent is thinking and searching..."):
        try:
            # Create a queue for real-time updates
            result_queue = queue.Queue()
            
            def run_research():
                try:
                    current_goal = research_goal
                    final_result = ""
                    
                    for i in range(st.session_state.max_iterations):
                        st.session_state.current_iteration = i
                        
                        # Act
                        iteration_result = agent.run(current_goal)
                        
                        # Store iteration data
                        iteration_data = {
                            'iteration': i + 1,
                            'goal': current_goal,
                            'result': iteration_result
                        }
                        
                        final_result = iteration_result
                        
                        # Reflect
                        improved_goal = reflect_and_improve(current_goal, iteration_result)
                        iteration_data['improved_goal'] = improved_goal
                        
                        st.session_state.iterations_data.append(iteration_data)
                        
                        # Add to messages
                        st.session_state.messages.append({
                            'role': 'assistant',
                            'content': f"**Iteration {i+1} Complete**\n\n**Result:**\n{iteration_result}\n\n**Improved Goal:**\n{improved_goal}"
                        })
                        
                        # Stop if complete
                        if "complete" in improved_goal.lower():
                            break
                        
                        current_goal = improved_goal
                        
                        # Small delay for UI
                        time.sleep(1)
                    
                    st.session_state.research_complete = True
                    st.session_state.messages.append({
                        'role': 'assistant',
                        'content': f"**🎯 FINAL RESEARCH RESULT**\n\n{final_result}"
                    })
                    
                except Exception as e:
                    st.session_state.messages.append({
                        'role': 'error',
                        'content': f"❌ Error: {str(e)}"
                    })
                    st.session_state.research_complete = True
            
            # Run research in a separate thread
            thread = threading.Thread(target=run_research)
            thread.start()
            thread.join(timeout=0.1)  # Small timeout to allow UI to update
            
            st.rerun()
            
        except Exception as e:
            st.error(f"An error occurred: {str(e)}")
            st.session_state.research_started = False
            st.session_state.research_complete = True

# Display research iterations
if st.session_state.iterations_data:
    st.markdown("---")
    st.markdown("### 📊 Research Progress")
    
    for i, data in enumerate(st.session_state.iterations_data, 1):
        with st.expander(f"📝 Iteration {i}", expanded=(i == len(st.session_state.iterations_data))):
            st.markdown(f'<p class="goal-text">🎯 Goal:</p>', unsafe_allow_html=True)
            st.info(data['goal'])
            
            st.markdown(f'<p class="goal-text">📊 Result:</p>', unsafe_allow_html=True)
            st.markdown(f'<div class="result-text">{data["result"]}</div>', unsafe_allow_html=True)
            
            if data.get('improved_goal'):
                st.markdown(f'<p class="goal-text">🔄 Improved Goal:</p>', unsafe_allow_html=True)
                st.markdown(f'<div class="improved-goal">{data["improved_goal"]}</div>', unsafe_allow_html=True)

# Display final result
if st.session_state.messages:
    st.markdown("---")
    st.markdown("### 📋 Research Output")
    
    for msg in st.session_state.messages:
        if msg['role'] == 'error':
            st.error(msg['content'])
        else:
            with st.chat_message("assistant"):
                st.markdown(msg['content'])

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: gray; padding: 10px;'>
        Made with ❤️ using Streamlit, LangChain, and Ollama | 
        <a href='https://github.com/yourusername/autonomous-research-agent'>GitHub</a>
    </div>
    """,
    unsafe_allow_html=True
)