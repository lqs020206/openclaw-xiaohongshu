#!/usr/bin/env python3
"""
每日 AI 热点搜索脚本
功能：搜索 5 个 AI 热点并通过 Slack 发送
"""

import sys
import os
import json
import subprocess
import requests
from datetime import datetime

def search_ai_hot_topics():
    """独家使用 DaheiAI 获取最新一期资讯并拆解为分点，同时追加一篇 Arxiv 最热 AI 论文，全量交给大模型提炼为两句话中文"""
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 开始请求 DaheiAI 最新一期及 Arxiv 最热论文...")
    
    import xml.etree.ElementTree as ET
    import urllib.request
    import urllib.parse
    import re
    import concurrent.futures
    
    hot_topics = []
    
    # 1. 抓取大黑单期多点内容
    try:
        res = requests.get('https://news.daheiai.com/rss.php', headers={'User-Agent': 'Mozilla/5.0'}, timeout=8)
        root = ET.fromstring(res.text)
        latest_item = root.find('.//item')
        if latest_item is None:
            print("  ❌ 未找到最新一期速报")
        else:
            issue_link = latest_item.find('link').text
            content_elem = latest_item.find('{http://purl.org/rss/1.0/modules/content/}encoded')
            html_content = content_elem.text if content_elem is not None else latest_item.find('description').text or ''
            
            # 使用正则精准切分每期速报中的各个 <li>
            items = re.findall(r'<li><strong>(.*?)</strong><br\s*/>(.*?)</li>', html_content, re.DOTALL | re.IGNORECASE)
            if items:
                for title, desc in items:
                    clean_title = re.sub('<[^<]+?>', '', title).strip()
                    clean_desc = re.sub('<[^<]+?>', '', desc).strip()
                    # 过滤掉末尾纯链接或Github等无实际阅读价值的引用条目
                    if 'http' in clean_title.lower() or 'github.com' in clean_title.lower() or len(clean_title) < 5:
                        continue
                    hot_topics.append({
                        'title': clean_title,
                        'url': issue_link,
                        'content': clean_desc,
                        'source': 'DaheiAI'
                    })
            else:
                # Fallback
                fallbacks = re.findall(r'<li>(.*?)</li>', html_content, re.DOTALL | re.IGNORECASE)
                for f in fallbacks:
                    clean_f = re.sub('<[^<]+?>', '', f).strip()
                    hot_topics.append({'title': clean_f[:30], 'url': issue_link, 'content': clean_f, 'source': 'DaheiAI'})
    except Exception as e:
        print(f"  ❌ DaheiAI 请求或解析失败: {e}")

    # 2. 追加一篇最热 AI 论文
    try:
        print("  🔍 请求 Arxiv 最前沿单篇论文...")
        res = requests.get('http://export.arxiv.org/api/query?search_query=cat:cs.AI&sortBy=lastUpdatedDate&sortOrder=descending&max_results=1', headers={'User-Agent': 'Mozilla/5.0'}, timeout=8)
        root = ET.fromstring(res.text)
        ns = {'atom': 'http://www.w3.org/2005/Atom'}
        entry = root.find('.//atom:entry', ns)
        if entry is not None:
             title = entry.find('atom:title', ns).text.replace('\n', ' ')
             summary = entry.find('atom:summary', ns).text.replace('\n', ' ')
             link = entry.find('atom:id', ns).text
             hot_topics.append({
                 'title': f"[Arxiv热点前沿论文] {title}",
                 'url': link,
                 'content': summary,
                 'source': 'Arxiv'
             })
    except Exception as e:
        print(f"  ❌ Arxiv 失败: {e}")

    # 3. 对所有提取出来的话题进行严酷的“两句话中文压缩”
    print(f"  🧠 正在交由大模型对 {len(hot_topics)} 条话题进行极简提炼（严格两句话）...")
    
    def summarize_topic(t):
        system_prompt = "You are an AI translator and summarizer. Read the title and abstract, then output exactly 2 sentences in CHINESE summarizing the core product or paper. DO NOT output any English. MUST BE CHINESE."
        user_prompt = f"标题：{t['title']}\n摘要：{t['content'][:600]}"
        
        for attempt in range(3):
            try:
                res_llm = requests.post(
                    "https://text.pollinations.ai/",
                    json={
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt}
                        ],
                        "model": "openai"
                    },
                    headers={'Content-Type': 'application/json'},
                    timeout=45
                )
                if res_llm.status_code == 200 and res_llm.text:
                    t['content'] = res_llm.text.strip()
                    break
            except requests.exceptions.Timeout:
                print(f"  ⚠️ 话题提取超时(尝试 {attempt+1}/3), 正在重试...")
            except Exception as e:
                print(f"  ❌ 话题提取失败: {e}")

    # 取消并发，采用顺序请求以防止翻译大模型（Pollinations API）将其视为重刷而拒绝服务/超时
    for t in hot_topics:
        summarize_topic(t)
            
    return hot_topics

def format_slack_message(topics, time_of_day_info):
    """格式化 Slack 消息"""
    greeting = time_of_day_info['greeting']
    
    message = {
        "blocks": [
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": f"🤖 {datetime.now().strftime('%Y-%m-%d')} AI 热点日报"
                }
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": greeting
                }
            }
        ]
    }

    # 添加每个话题
    for i, topic in enumerate(topics, 1):
        # 标题稍微放宽一点展示长度
        display_title = topic['title'][:50] + "..." if len(topic['title']) > 50 else topic['title']
        message["blocks"].append({
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"*{i}. {display_title}*\n{topic['content']}"
            }
        })

    # 添加操作提示
    message["blocks"].extend([
        {
            "type": "divider"
        },
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": "💡 *回复选择：*\n`制作小红书 [编号]` - 例如：`制作小红书 1,3,5`\n`制作小红书 全部` - 制作所有话题"
            }
        }
    ])

    return message

def send_to_slack(webhook_url, message):
    """发送消息到 Slack"""
    try:
        response = requests.post(webhook_url, json=message, timeout=10)
        if response.status_code == 200:
            print(f"✅ 消息已发送到 Slack")
            return True
        else:
            print(f"❌ Slack 发送失败: {response.status_code}")
            print(response.text)
            return False
    except Exception as e:
        print(f"❌ 发送到 Slack 时出错: {e}")
        return False

def save_topics_to_file(topics, time_of_day_info):
    """保存话题到文件供后续使用"""
    with open('/tmp/ai_hot_topics.json', 'w', encoding='utf-8') as f:
        json.dump({
            'date': datetime.now().strftime('%Y-%m-%d'),
            'time_of_day': time_of_day_info['code'],
            'topics': topics
        }, f, ensure_ascii=False, indent=2)
    print("💾 话题已保存到 /tmp/ai_hot_topics.json")

def main():
    # 检查 Slack Webhook URL
    slack_webhook = os.environ.get('SLACK_WEBHOOK_URL')

    if not slack_webhook:
        # 尝试从配置文件读取
        config_file = '/mnt/sda/liangqiushi/.openclaw/workspace/ai_hotspot_config.json'
        if os.path.exists(config_file):
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
                slack_webhook = config.get('slack_webhook_url')

    if not slack_webhook:
        print("❌ 未配置 Slack Webhook URL")
        print("请设置环境变量 SLACK_WEBHOOK_URL 或配置文件")
        print("\n配置文件位置: /mnt/sda/liangqiushi/.openclaw/workspace/ai_hotspot_config.json")
        print('\n示例配置:')
        print(json.dumps({
            'slack_webhook_url': 'https://hooks.slack.com/services/YOUR/WEBHOOK/URL',
            'slack_channel': '#your-channel'
        }, indent=2))
        sys.exit(1)

    print(f"{'='*60}")
    print(f"AI 热点搜索任务")
    print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}\n")

    # 搜索热点
    topics = search_ai_hot_topics()

    print(f"\n🔥 搜索到 {len(topics)} 个热点话题")

    if not topics:
        print("⚠️ 未搜索到任何热点")
        return

    # 判断时间段
    hour = datetime.now().hour
    if hour < 12:
        time_of_day_info = {
            'code': 'morning',
            'greeting': "🌞 *早安！* 开启一天通勤时光，为您准备了今日最快 AI 简讯（风格：简明扼要）。请选择你想制作小红书笔记的主题："
        }
    elif hour < 18:
        time_of_day_info = {
            'code': 'afternoon',
            'greeting': "☕ *下午好！* 深度钻研时间，为您发掘了前沿论文与极客进展（风格：硬核拆解）。请选择你想制作小红书笔记的主题："
        }
    else:
        time_of_day_info = {
            'code': 'evening',
            'greeting': "🌃 *晚安！* 生产力提升时分，这些 AI 进展或工具推荐可能会帮到您（风格：干货盘点）。请选择你想制作小红书笔记的主题："
        }

    # 保存到文件
    save_topics_to_file(topics, time_of_day_info)

    # 格式化消息
    slack_message = format_slack_message(topics, time_of_day_info)

    # 发送到 Slack
    success = send_to_slack(slack_webhook, slack_message)

    if success:
        print(f"\n✅ 任务完成！等待你的选择...")
    else:
        print(f"\n❌ 发送失败")

if __name__ == "__main__":
    main()
