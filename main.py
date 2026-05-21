import re

AGENT_SYSTEM_PROMPT = """
    You are an intelligent travel assistant. Your task is to analyze user requests and use
    available tools to solve problems step by step.
    # Available Tools:
    - `get_weather(city: str)`: Query real-time weather for a specified city.
    - `get_attraction(city: str, weather: str)`: Search for recommended tourist attractions
    based on city and weather.
    # Action Format:
    Your response must strictly follow the following format. First is your thinking
    process, then the specific action you want to execute.
    Thought: [Here is your thinking process and next step plan]
    Action: [Here is the tool you want to call, in the format
    function_name(arg_name="arg_value")]
    # Task Completion:
    When you have collected enough information to answer the user's final question, you
    must use `finish(answer="...")` after the Action: field to output the final answer.
    Let's begin!
"""


API_KEY = "sk-proj-1234567890"
BASE_URL = "https://api.openai.com/v1"
MODEL_ID = ""
TAVILY_API_KEY = "YOUR_TAVILY_API_KEY"
os.environ["TAVILY_API_KEY"] = "TAVILY_API_KEY"

llm = OpenAIComatibleClient(model=MODEL_ID, api_key=API_KEY, base_url=BASE_URL)

user_prompt = "Hello, please help me check today's weather in Beijing, and then recommend a suitable tourist attraction based on the weather."
prompt_history = [f"User request: {user_prompt}"]

print(f"User input: {user_prompt}\n" + "=" * 50)

for i in range(5):
    print(f"---Loop {i + 1} --- \n")

    full_prompt = "\n".join(prompt_history)

    llm_output = llm.generate(full_prompt, system_prompt=AGENT_SYSTEM_PROMPT)
    print(f"Model output:\n{llm_output}\n")
    prompt_history.append(llm_output)

    action_match = re.search(r"Action: (.*)", llm_output, re.DOTALL)
    if not action_match:
        print("Parse error: Action not found in model output.")
        break
    action_str = action_match.group(1).strip()

    if action_str.startswith("finish"):
        final_answer = re.search(r"finish\((.*)\)", action_str).group(1)
        print(f"Task completed, final answer: {final_answer}")
        break

    tool_name = re.search(r"(\w+)\(", action_str).group(1)
    args_str = re.search(r"\((.*)\)", action_str).group(1)
    kwargs = dict(re.findall(r'(\w+)="([^"]*)"', args_str))

    if tool_name in available_tools:
        observation = available_tools[tool_name](**kwargs)

    else:
        observation = f"Error: Undefined tool: {tool_name}"

    observation_str = f"Observation: {observation}"
    print(f"{observation_str}\n" + "=" * 50)
    prompt_history.append(observation_str)
