import os
from openai import OpenAI
import json
#定义计算器函数
def calculate(expr):
    try:
        num = eval(expr)
        return num
    except Exception as e:
        print(f"计算错误：{e}")
        return "表达式错误"

#设计系统提示词
system_prompt ="""
        你是一个助手，如果用户需要计算数学表达式，你必须输出一个json对象，
        格式为{"tool":"calculator","expr":"要计算的表达式"}
        如果用户不需要计算，就正常回答。
"""

#创建与AI大模型客户端交互的对象
client = OpenAI(
                api_key=os.environ.get('DEEPSEEK_API_KEY'),
                base_url="https://api.deepseek.com")

#定义对话主函数
history = [{"role":"system","content":system_prompt}]
def chat(user_prompt,history):

    #定义临时局部变量messages
    messages = [
    *history,
    {"role":"user","content":user_prompt}
    ]

    #调用大模型API
    response = client.chat.completions.create(
        model="deepseek-v4-pro",
        messages=messages,
        stream=False,
        reasoning_effort="high",
        extra_body={"thinking": {"type": "enabled"}}
    )
    system_reply = response.choices[0].message.content

    try:
        #判断系统返回的content是否为json格式
        data = json.loads(system_reply) #{"tool":"calculator","expr":"要计算的表达式"}
        if data["tool"] == "calculator":
            expr = data["expr"]
            calc_result = calculate(expr)
            messages.append({"role":"assistant","content":system_reply})
            messages.append({"role":"user","content": f"工具返回结果：{calc_result}，请用自然语言回答。"})
            #第二次调用大模型
            try:
                response = client.chat.completions.create(
                    model="deepseek-v4-pro",
                    messages=messages,
                    stream=False,
                    reasoning_effort="high",
                    extra_body={"thinking": {"type": "enabled"}}
                )
                finally_reply = response.choices[0].message.content
            except Exception as e:
                finally_reply = f"生成回答时出错：{e}"
            #更新历史
            history.append({"role": "user", "content": user_prompt})
            history.append({"role":"assistant","content":finally_reply})
            return finally_reply,history
        else:
            nomal_reply = "收到未知指令，已当作普通消息处理。"
            history.append({"role": "user", "content": user_prompt})
            history.append({"role": "assistant", "content": system_reply})
            return nomal_reply,history
    except json.JSONDecodeError:
        history.append({"role": "user", "content": user_prompt})
        history.append({"role": "assistant", "content": system_reply})
        return system_reply,history
user_prompt = input("请输入信息：")
while user_prompt != "quit":
    reply,new_history = chat(user_prompt,history)
    history = new_history
    print(reply)
    user_prompt = input("请输入信息：")



