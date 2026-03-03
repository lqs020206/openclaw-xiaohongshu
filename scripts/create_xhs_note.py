#!/usr/bin/env python3
"""
基于选定的 AI 热点制作小红书笔记
"""

import json
import subprocess
import os
import sys
from datetime import datetime

def load_data():
    """加载已搜索的热点话题和时间段数据"""
    topics_file = '/tmp/ai_hot_topics.json'
    
    if not os.path.exists(topics_file):
        print("❌ 未找到热点话题文件")
        print("请先运行 AI 热点搜索任务")
        return None, None
    
    with open(topics_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
        return data.get('topics', []), data.get('time_of_day', 'afternoon')

def generate_xiaohongshu_note(topic, time_of_day='afternoon'):
    """基于话题生成长篇爆款小红书文案（约1000字）"""
    print(f"  📝 正在交由 AI 深度撰写 '{topic['title'][:20]}...' 的长篇图文({time_of_day}模式)...")
    import urllib.request
    import urllib.parse
    title = topic.get('title', '')
    content = topic.get('content', '')
    url = topic.get('url', '')
    
    if time_of_day == 'morning':
        persona = "请作为小红书科技干聊博主，写一篇【早中短资讯】。要求：1. 【标题严令】标题必须控制在 20 个字以内，带Emoji；2. 风格极简精炼，适合通勤快速阅读；3. 【字数严令】正文内容必须在 300-400 字之间，绝不能超过 500 字！4. 【视觉排版】全文必须高频使用 Emoji 表情符号，充当视觉锚点，吸引粉丝眼球。"
    elif time_of_day == 'evening':
        persona = "请作为小红书效率工具博主，写一篇关于科技工具的晚盘点。要求：1. 【标题严令】标题必须控制在 20 个字以内，带Emoji；2. 侧重于【干货展示】、或“提升生产力”；3. 【字数严令】正文内容必须在 300-400 字之间，绝不能超过 500 字！4. 【视觉排版】全文必须高频使用 Emoji 表情符号，充当视觉锚点，吸引粉丝眼球。"
    else:
        persona = "请作为小红书爆款科技博主，写一篇科技话题深度精华解析文。要求：1. 【标题严令】标题必须控制在 20 个字以内，带Emoji；2. 深入浅出讲解硬核原理；3. 【字数严令】正文内容必须在 300-400 字之间，绝不能超过 500 字！4. 【视觉排版】全文必须高频使用 Emoji 表情符号，充当视觉锚点，吸引粉丝眼球。"

    prompt = f"{persona}\n\n话题：【{title}】\n参考资料：{content}\n注意：回复纯净的小红书文案，小红书的标题请务必控制在 20 个字以内（否则会被截断），正文字数请控制在 400 字左右，大量使用 Emoji，绝对不要啰嗦冗长！"
    encoded = urllib.parse.quote(prompt)
    api_url = f"https://text.pollinations.ai/prompt/{encoded}"
    
    try:
        req = urllib.request.Request(api_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=120) as res:
            ai_text = res.read().decode('utf-8')
            # 严格限制长度，为后面的标签留出空间
            if len(ai_text) > 800:
                ai_text = ai_text[:800] + "...\n(受字数限制，部分内容截断)"
    except Exception as e:
        print(f"    ⚠️ AI撰写失败，使用后备文案: {e}")
        ai_text = f"{title}\n\n{content}"

    xhs_content = f"{ai_text}\n\n🔗 原文链接: {url[:30]}\n\n#AI #科技"

    # 尝试从大模型生成的文本中提取短标题，如果没有则截断原始标题
    final_title = title
    first_line = ai_text.strip().split('\n')[0]
    if len(first_line) > 2 and len(first_line) <= 25:
        final_title = first_line.replace('#', '').strip()
        
    return {
        'title': final_title[:20],
        'content': xhs_content,
        'source_url': url
    }

def generate_ai_image_for_topic(topic, base_save_path, time_of_day):
    """获取AI配图 - 调用用户内置的 Zhipu BigModel (CogView-3) 生成3张风格不同的图片"""
    print(f"  🎨 开始使用 Zhipu AI (CogView-3) 生成 '{topic['title'][:20]}...' 的3张高级配图...")
    import requests
    import json
    
    # 提取 API Key
    api_key = None
    try:
        with open("/mnt/sda/liangqiushi/.openclaw/agents/main/agent/models.json", 'r') as f:
            models_data = json.load(f)
            api_key = models_data.get('providers', {}).get('zai', {}).get('apiKey')
    except Exception as e:
        print(f"    ⚠️ 读取 Zhipu API 密钥失败: {e}")
        
    if not api_key:
        print("    ❌ 无法获取 Zhipu API Key")
        return []

    url = 'https://open.bigmodel.cn/api/paas/v4/images/generations'
    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json'
    }
    
    title = topic.get('title', '').replace('"', '').replace('\n', ' ')
    context = topic.get('content', '').replace('"', '').replace('\n', ' ')[:100]
    
    # 根据时间段微调画面风格
    if time_of_day == 'morning':
        time_style = "bright morning light, clear, optimistic tech mood"
    elif time_of_day == 'evening':
        time_style = "night time cyberpunk, neon lit, dark mode hacker aesthetic"
    else:
        time_style = "professional studio lighting, sleek modern corporate tech"

    prompts = [
        # Image 1: 整体技术概念/场景 (Overall Conceptual View)
        f"A hyper-realistic wide-angle environment shot representing the core concept of '{title}', context details: '{context}', {time_style}, showing the big picture of this technology, 8k resolution, cinematic lighting, masterpiece.",
        # Image 2: 实际应用场景/交互 (Practical Application Scene)
        f"A close-up shot of a modern workplace or human interacting with the application of '{title}', context details: '{context}', {time_style}, showing how this technology is used in real life, highly detailed, realistic.",
        # Image 3: 抽象数据流/最终效果展示 (Abstract Data / Impact Effect)
        f"A visually striking infographic or abstract data flow visualization representing the impact and results of '{title}', context details: '{context}', {time_style}, glowing elements, futuristic dashboard style, high definition."
    ]
    
    saved_paths = []
    
    for i, prompt in enumerate(prompts):
        data = {
            'model': 'cogview-3',
            'prompt': prompt
        }
        
        try:
            print(f"    ⏳ 生成图片 {i+1}/3...")
            response = requests.post(url, headers=headers, json=data, timeout=60)
            res_json = response.json()
            
            if response.status_code == 200 and 'data' in res_json and len(res_json['data']) > 0:
                img_url = res_json['data'][0]['url']
                
                # 下载图片
                img_res = requests.get(img_url, timeout=30)
                if img_res.status_code == 200:
                    current_path = base_save_path.replace('.png', f'_{i+1}.png')
                    with open(current_path, 'wb') as f:
                        f.write(img_res.content)
                    saved_paths.append(current_path)
                    print(f"      ✅ 图片 {i+1} 下载成功")
                else:
                    print(f"      ❌ 图片 {i+1} 下载失败 (HTTP {img_res.status_code})")
            else:
                print(f"      ❌ API 请求图片 {i+1} 失败: {res_json}")
        except Exception as e:
            print(f"      ❌ 生成图片 {i+1} 时发生错误: {e}")
            
    return saved_paths

def publish_to_xiaohongshu(note_data, image_paths):
    """保存笔记到小红书草稿箱"""
    print(f"\n{'='*60}")
    print(f"保存小红书草稿")
    print(f"{'='*60}\n")
    print(f"标题: {note_data['title']}")
    print(f"图片: {image_paths}")
    
    if isinstance(image_paths, str):
        image_paths = [image_paths]
        
    import json
    images_json_str = json.dumps(image_paths)
    
    # 调用小红书保存草稿
    try:
        cmd = [
            'mcporter', '--config', '/mnt/sda/liangqiushi/.openclaw/workspace/config/mcporter.json',
            'call', 'xiaohongshu.publish_content',
            f'title={note_data["title"]}',
            f'content={note_data["content"]}',
            f'images={images_json_str}',
            f'tags=["AI", "程序员", "开发工具", "谷歌"]'
        ]
        
        # 确保PATH中包含mcporter
        env = os.environ.copy()
        env['PATH'] = env.get('PATH', '') + ':/mnt/sda/liangqiushi/.gemini/antigravity/scratch/../scratch/openclaw_env/node-v22.14.0-linux-x64/bin'
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=180, env=env)
        
        print(f"\n{result.stdout}")
        if result.stderr:
            print(f"错误: {result.stderr}")
        
        success_keywords = ["草稿", "完成", "成功"]
        failure_keywords = ["失败", "错误", "最大长度为", "超时"]
        
        stdout = result.stdout or ""
        stderr = result.stderr or ""
        
        is_success = any(k in stdout for k in success_keywords) and not any(k in stdout for k in failure_keywords) and not stderr
        
        if is_success:
            return True
        else:
            return False
            
    except Exception as e:
        print(f"❌ 保存草稿失败: {e}")
        return False

def main():
    # 解析参数
    indices = sys.argv[1] if len(sys.argv) > 1 else None
    
    # 加载话题
    topics, time_of_day = load_data()
    
    if not topics:
        return
    
    # 确定要制作的话题
    selected_topics = []
    
    if indices == '全部' or indices == 'all':
        selected_topics = topics
    elif indices:
        # 解析索引 (例如 "1,3,5")
        try:
            idx_list = [int(i.strip()) for i in indices.split(',')]
            selected_topics = [topics[i-1] for i in idx_list if 0 < i <= len(topics)]
        except ValueError:
            print("❌ 索引格式错误")
            print("正确格式: 1,3,5 或 全部")
            return
    else:
        # 显示可用话题
        print("📋 可用的话题:")
        for i, topic in enumerate(topics, 1):
            print(f"  {i}. {topic['title'][:50]}...")
        print("\n请使用: 制作小红书 [索引,索引,...] 或 制作小红书 全部")
        return
    
    if not selected_topics:
        print("⚠️ 未选择任何话题")
        return
    
    print(f"\n🚀 将制作 {len(selected_topics)} 个小红书笔记")
    
    # 处理每个话题
    success_count = 0
    
    for i, topic in enumerate(selected_topics, 1):
        print(f"\n[{i}/{len(selected_topics)}] 处理话题: {topic['title'][:50]}...")
        
        # 生成笔记内容
        note_data = generate_xiaohongshu_note(topic, time_of_day)
        
        # 生成配图
        image_base_name = f"xhs_topic_{i}_{topic.get('id', 'temp')}.png"
        image_base_path = f"/tmp/{image_base_name}"
        
        image_paths = generate_ai_image_for_topic(topic, image_base_path, time_of_day)
        
        if len(image_paths) > 0:
            # 保存到小红书
            save_success = publish_to_xiaohongshu(note_data, image_paths)
            if save_success:
                success_count += 1
                print("  ✅ 成功保存到草稿箱")
            else:
                print("  ❌ 保存草稿失败")
        else:
            print("  ⚠️ 跳过此话题（全部 3 张配图生成失败）")
        
        # 延迟避免请求过快
        if i < len(selected_topics):
            import time
            time.sleep(3)
    
    # 总结
    print(f"\n{'='*60}")
    print(f"任务完成")
    print(f"{'='*60}")
    print(f"总计: {len(selected_topics)} 个")
    print(f"成功: {success_count} 个")
    print(f"失败: {len(selected_topics) - success_count} 个")

if __name__ == "__main__":
    main()
