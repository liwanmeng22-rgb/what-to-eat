import streamlit as st
import random
import requests
import json

# --- 页面配置 ---
st.set_page_config(
    page_title="今天吃什么？",
    page_icon="🍽️",
    layout="centered"
)

# --- 固定菜单（100道家常菜+速食）---
MENU = [
    # === 经典家常菜（20道）===
    "宫保鸡丁", "番茄牛腩", "清炒时蔬", "三明治", "沙拉", "麻辣烫",
    "鱼香肉丝", "糖醋排骨", "红烧肉", "可乐鸡翅", "红烧茄子", "地三鲜",
    "西红柿炒蛋", "青椒肉丝", "酸辣土豆丝", "干锅花菜", "蒜蓉西兰花",
    "麻婆豆腐", "回锅肉", "水煮鱼", "辣子鸡", "夫妻肺片", "酸菜鱼",

    # === 快手小炒（15道）===
    "青椒炒肉", "洋葱炒蛋", "蒜苔炒肉", "韭菜炒蛋", "豆角炒肉",
    "茄子炒肉", "苦瓜炒蛋", "西葫芦炒肉", "白菜炖豆腐", "土豆炖排骨",
    "莴笋炒肉", "木耳炒蛋", "香菇青菜", "肉末茄子", "蒜蓉空心菜",

    # === 盖饭/拌饭类（10道）===
    "卤肉饭", "咖喱鸡肉饭", "黑椒牛柳饭", "照烧鸡腿饭", "番茄肥牛饭",
    "猪脚饭", "烧鸭饭", "叉烧饭", "肉燥饭", "滑蛋牛肉饭",

    # === 面食/粉类（10道）===
    "番茄鸡蛋面", "炸酱面", "热干面", "酸辣粉", "螺蛳粉",
    "牛肉面", "担担面", "葱油拌面", "阳春面", "重庆小面",

    # === 速食/懒人餐（15道）===
    "方便面加蛋", "自热火锅", "速冻水饺", "速冻馄饨", "速冻汤圆",
    "自热米饭", "速食意面", "速食炒饭", "泡面", "速冻包子",
    "速冻烧麦", "速冻春卷", "即食鸡胸肉", "即食牛肉", "代餐粥",

    # === 外卖常点（15道）===
    "黄焖鸡米饭", "沙县小吃", "兰州拉面", "煲仔饭", "麻辣香锅",
    "烧烤", "炸鸡", "汉堡", "披萨", "寿司",
    "手抓饼", "煎饼果子", "肉夹馍", "凉皮", "关东煮",

    # === 轻食/健康餐（10道）===
    "鸡胸肉沙拉", "牛油果沙拉", "藜麦饭", "糙米饭", "水煮鸡胸",
    "蒸鱼", "白灼虾", "凉拌黄瓜", "凉拌木耳", "水果酸奶",

    # === 汤/锅类（5道）===
    "紫菜蛋花汤", "番茄蛋汤", "酸辣汤", "排骨汤", "鸡汤"
]

# --- 使用智谱AI API (免费且简单) ---
# 请替换成你自己的 API Key，这里使用一个占位符，实际使用时请替换
# 免费申请: https://open.bigmodel.cn/
API_KEY = "107cbd397228404996c8ffe00730587a.pZxomQCynhnebf7a"  # 请替换为你的真实API Key

def get_ai_recommendation(flavor):
    """
    调用智谱AI API 推荐一道菜
    flavor: '随便吃', '想吃辣', '想吃清淡'
    """
    # 构建提示词
    if flavor == "想吃辣":
        prompt = f"从以下菜单中推荐一道辣味菜，只返回菜名，不要其他内容。菜单：{', '.join(MENU)}"
    elif flavor == "想吃清淡":
        prompt = f"从以下菜单中推荐一道清淡口味的菜，只返回菜名，不要其他内容。菜单：{', '.join(MENU)}"
    else:  # 随便吃
        prompt = f"从以下菜单中随机推荐一道菜，只返回菜名，不要其他内容。菜单：{', '.join(MENU)}"
    
    # 如果未设置API Key，使用随机推荐作为降级方案
    if API_KEY == "YOUR_ZHIPU_API_KEY":
        return random.choice(MENU)
    
    try:
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {API_KEY}"
        }
        data = {
            "model": "glm-4-flash",  # 使用免费模型
            "messages": [
                {"role": "system", "content": "你是一个美食推荐助手，只返回菜名。"},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7,
            "max_tokens": 20
        }
        response = requests.post(
            "https://open.bigmodel.cn/api/paas/v4/chat/completions",
            headers=headers,
            json=data,
            timeout=5
        )
        if response.status_code == 200:
            result = response.json()
            dish = result['choices'][0]['message']['content'].strip()
            # 简单的清洗，确保返回的菜在菜单中
            for item in MENU:
                if item in dish:
                    return item
            # 如果没有匹配，返回随机
            return random.choice(MENU)
        else:
            return random.choice(MENU)
    except Exception as e:
        # 出错时降级为随机
        return random.choice(MENU)

# --- 页面标题 ---
st.markdown("<h1 style='text-align: center;'>🍜 今天吃什么？</h1>", unsafe_allow_html=True)
st.markdown("<hr>", unsafe_allow_html=True)

# --- 显示推荐结果（如果有） ---
if 'recommendation' not in st.session_state:
    st.session_state.recommendation = None

# --- 三个主要按钮 ---
col1, col2, col3 = st.columns(3)

with col1:
    if st.button("🎲 随便吃", use_container_width=True):
        st.session_state.recommendation = get_ai_recommendation("随便吃")

with col2:
    if st.button("🌶️ 想吃辣", use_container_width=True):
        st.session_state.recommendation = get_ai_recommendation("想吃辣")

with col3:
    if st.button("🥬 想吃清淡", use_container_width=True):
        st.session_state.recommendation = get_ai_recommendation("想吃清淡")

# --- 显示推荐结果 ---
if st.session_state.recommendation:
    st.markdown("<br>", unsafe_allow_html=True)
    # 大号字体显示在中央
    st.markdown(
        f"<h1 style='text-align: center; font-size: 80px; color: #FF6B6B;'>{st.session_state.recommendation}</h1>",
        unsafe_allow_html=True
    )
    
    # 再来一次按钮
    if st.button("🔄 再来一次", use_container_width=True):
        # 随机推荐一道，保持风格一致
        st.session_state.recommendation = get_ai_recommendation("随便吃")
        st.rerun()

# --- 显示菜单参考（小字） ---
st.markdown("<br><hr>", unsafe_allow_html=True)
st.caption(f"📋 今日菜单共 {len(MENU)} 道：{', '.join(MENU)}")

# --- 页面底部提示（如何设置API Key） ---
with st.expander("🔑 如何设置API Key（免费）"):
    st.markdown("""
    1. 访问 [智谱AI开放平台](https://open.bigmodel.cn/) 注册账号
    2. 在控制台创建API Key
    3. 将代码中的 `YOUR_ZHIPU_API_KEY` 替换为你的API Key
    4. 如果不设置，程序将使用随机推荐（但依然可以正常使用）
    """)