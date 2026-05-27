"""
微信公众号文章一键下载工具 v2.0
粘贴公众号链接 -> 自动生成公众号/小红书图文素材包
"""
import sys as _sys, os as _os, datetime as _dt
_BOOT_DIR = _os.path.dirname(_os.path.abspath(__file__))
_BOOT_LOG = _os.path.join(_BOOT_DIR, "boot.log")
def _boot(msg):
    try:
        with open(_BOOT_LOG, 'a', encoding='utf-8') as _bf:
            _bf.write(f"[{_dt.datetime.now()}] {msg}\n")
    except:
        pass
_boot(f"=== SCRIPT START === Python {_sys.version}  CWD={_os.getcwd()}")

try:
    import tkinter as tk
    from tkinter import ttk, messagebox
    _boot("tkinter imported OK")
except Exception as _e:
    _boot(f"tkinter IMPORT FAILED: {_e}")
    raise

import threading, json, re, html as html_mod, os, sys, time, glob, subprocess, shutil, traceback, datetime

try:
    from PIL import Image
    _boot("PIL imported OK")
except Exception as _e:
    _boot(f"PIL IMPORT FAILED: {_e}")
    raise

import urllib.request

def log_crash(exc_type, exc_val, exc_tb):
    tb_str = ''.join(traceback.format_exception(exc_type, exc_val, exc_tb))
    _boot(f"[{datetime.datetime.now()}] RUNTIME CRASH\n{tb_str}\n")
    sys.__excepthook__(exc_type, exc_val, exc_tb)

sys.excepthook = log_crash
_boot("Crash handler installed")

# ============ CONFIG ============
TARGET_BASE = r"G:\MM\自媒体\公众号\专业图集\06-网站下载标准化\公众号"
CANVAS_W = 1080
CANVAS_H = 1440
MERGE_GAP = 2
MERGE_BG = (34, 34, 34)
MAX_COPY_CHARS = 800

# ============ HASHTAG ENGINE ============
BASE_TAGS = [
    "建筑设计", "建筑美学", "建筑案例", "建筑空间", "建筑摄影",
    "建筑灵感", "建筑师", "每日建筑", "设计美学", "空间美学"
]

TAG_RULES = [
    (["住宅", "别墅", "独栋", "家", "居住", "社区"], ["住宅设计", "住宅建筑", "独栋住宅"]),
    (["改造", "更新", "翻新", "修缮", "重塑"], ["建筑改造", "旧建筑改造", "城市更新"]),
    (["公建", "公共建筑", "文化", "博物馆", "图书馆", "学校", "幼儿园", "展览"], ["公共建筑", "文化建筑"]),
    (["办公", "写字楼", "总部", "工作室"], ["办公建筑", "办公设计"]),
    (["商业", "零售", "店铺", "商店", "旗舰店", "商场"], ["商业空间", "商业设计"]),
    (["酒店", "民宿", "旅馆", "度假", "旅宿"], ["酒店设计", "民宿设计"]),
    (["景观", "公园", "庭院", "花园", "园林"], ["景观设计", "庭院设计"]),
    (["室内", "家装", "精装", "内部"], ["室内设计", "室内改造"]),
    (["公寓", "集合住宅", "高层住宅"], ["公寓设计", "集合住宅"]),
    (["深圳"], ["深圳建筑", "深圳"]), (["上海"], ["上海建筑", "上海"]),
    (["北京"], ["北京建筑", "北京"]), (["杭州"], ["杭州建筑", "杭州"]),
    (["成都"], ["成都建筑", "成都"]), (["广州"], ["广州建筑", "广州"]),
    (["乡村", "农村", "村落", "村庄"], ["乡村振兴", "乡村建筑", "村落更新"]),
    (["木", "木材", "木结构", "木质"], ["木结构", "木建筑", "材料美学"]),
    (["砖", "红砖", "青砖"], ["砖建筑", "材料美学"]),
    (["混凝土", "清水混凝土"], ["混凝土建筑", "清水混凝土"]),
    (["钢", "钢结构", "金属"], ["钢结构", "金属材料"]),
    (["玻璃"], ["玻璃幕墙", "材料美学"]),
    (["石材", "石头", "水磨石", "瓷砖"], ["石材建筑", "材料美学"]),
    (["传统", "文化", "习俗", "岭南", "风水", "祠堂"], ["传统与现代", "中国文化", "岭南建筑"]),
    (["天井", "院落", "庭院", "院子", "中庭"], ["天井", "院落空间", "庭院设计"]),
    (["可持续", "绿色", "节能", "生态", "环保"], ["可持续建筑", "绿色建筑", "生态设计"]),
    (["社区", "邻里", "社交", "公共", "共享"], ["社区营造", "人居环境"]),
    (["光", "采光", "光影", "阳光"], ["光影设计", "建筑采光"]),
    (["立面", "幕墙", "表皮"], ["建筑立面", "建筑表皮"]),
    (["黑", "暗", "深色", "深色调"], ["深色建筑", "暗黑美学"]),
    (["切面", "折面", "棱角", "几何"], ["几何建筑", "折面造型"]),
    (["水", "水景", "水面", "倒影"], ["水景设计", "建筑与水"]),
    (["奢", "高端", "豪宅", "豪华"], ["高端住宅", "奢居设计"]),
]

PADDING_TAGS = [
    "生活美学", "人居环境", "设计灵感", "建筑细节", "建筑构造",
    "建筑打卡", "城市观察", "空间营造", "当代建筑", "构造细部",
    "品质生活", "设计趋势", "高端住宅", "建筑艺术", "空间美学",
    "极简设计", "设计语言", "材质美学", "光影艺术", "空间体验"
]

# Image category keywords for classification
CAT_KW = {
    "建筑外观": ["鸟瞰", "街景", "外观", "立面", "远景", "全景", "入口", "围墙", "大门", "檐口", "屋顶", "肌理", "规划", "范围", "沿街", "整体", "塔楼", "裙房"],
    "建筑细部": ["细部", "细节", "材料", "水磨石", "瓷砖", "外墙", "墙面", "构造", "节点", "纹理", "材质", "红", "铺地", "石材", "金属", "玻璃", "切面", "折面"],
    "室内空间": ["客厅", "餐厅", "卧室", "厨房", "楼梯", "走廊", "室内", "家具", "露台", "庭院", "院子", "花园", "起居", "大堂", "会所", "样板间", "架空层", "地库"],
    "分析图": ["平面图", "剖面", "剖透视", "分析图", "概念图", "模型", "示意图", "对比", "方案", "推敲", "视频", "总图", "鸟瞰图", "爆炸图", "diagram"],
}


# ============ GUI APP ============
class WechatApp:
    def __init__(self, root):
        self.root = root
        self.root.title("公众号文章下载助手")
        self.root.geometry("720x680")
        self.root.minsize(600, 520)
        self.root.configure(bg='#f0f0f0')
        self._build_ui()
        self.output_dir = None
        self.processing = False

    def _build_ui(self):
        main = ttk.Frame(self.root, padding=15)
        main.pack(fill='both', expand=True)

        ttk.Label(main, text="微信公众号文章一键下载",
                  font=('Microsoft YaHei', 16, 'bold')).pack(pady=(0, 12))

        url_frame = ttk.LabelFrame(main, text="文章链接", padding=10)
        url_frame.pack(fill='x', pady=(0, 8))

        self.url_var = tk.StringVar()
        ttk.Entry(url_frame, textvariable=self.url_var,
                  font=('Consolas', 10)).pack(fill='x', side='left', expand=True, padx=(0, 8))

        self.go_btn = ttk.Button(url_frame, text="开始处理", command=self._start)
        self.go_btn.pack(side='right')

        ttk.Label(url_frame, text="粘贴微信公众号文章链接，如 https://mp.weixin.qq.com/s/xxxxx",
                  foreground='gray', font=('Microsoft YaHei', 8)).pack(anchor='w', pady=(4, 0))

        prog_frame = ttk.LabelFrame(main, text="处理日志", padding=8)
        prog_frame.pack(fill='both', expand=True, pady=(0, 8))

        self.log = tk.Text(prog_frame, height=16, wrap='word', font=('Consolas', 9),
                           state='disabled', bg='#1e1e1e', fg='#d4d4d4', relief='flat', padx=8, pady=6)
        self.log.pack(fill='both', expand=True, side='left')

        sb = ttk.Scrollbar(prog_frame, command=self.log.yview)
        sb.pack(side='right', fill='y')
        self.log.configure(yscrollcommand=sb.set)

        bottom = ttk.Frame(main)
        bottom.pack(fill='x')

        self.out_var = tk.StringVar(value="输出目录: 等待处理...")
        ttk.Label(bottom, textvariable=self.out_var,
                  font=('Microsoft YaHei', 9), foreground='#569cd6').pack(side='left')

        self.open_btn = ttk.Button(bottom, text="打开文件夹", command=self._open_folder, state='disabled')
        self.open_btn.pack(side='right')

    def _log(self, msg):
        self.log.configure(state='normal')
        self.log.insert('end', msg + '\n')
        self.log.see('end')
        self.log.configure(state='disabled')

    def _open_folder(self):
        if self.output_dir and os.path.exists(self.output_dir):
            subprocess.Popen(['explorer', self.output_dir])

    def _start(self):
        if self.processing:
            return
        url = self.url_var.get().strip()
        if not url:
            messagebox.showwarning("提示", "请先粘贴文章链接")
            return
        if 'mp.weixin.qq.com' not in url:
            messagebox.showerror("错误", "请输入微信公众号文章链接\n格式: https://mp.weixin.qq.com/s/xxxxx")
            return

        self.processing = True
        self.go_btn.configure(state='disabled')
        self.open_btn.configure(state='disabled')
        self.log.configure(state='normal')
        self.log.delete('1.0', 'end')
        self.log.configure(state='disabled')
        self.output_dir = None
        threading.Thread(target=self._run, args=(url,), daemon=True).start()

    def _run(self, url):
        try:
            self._pipeline(url)
        except Exception as e:
            tb = traceback.format_exc()
            self._log(f"\n!!! 错误: {e}")
            self._log(tb[-1000:])
            _boot(f"Pipeline Error\n{tb}")
            messagebox.showerror("处理出错", f"{e}\n\n详细错误已写入 boot.log")
        finally:
            self.processing = False
            self.root.after(0, lambda: self.go_btn.configure(state='normal'))

    # ============ PIPELINE ============
    def _pipeline(self, url):
        self._log("=" * 50)
        self._log(f"  公众号文章下载助手 v2.0")
        self._log(f"  URL: {url[:60]}...")
        self._log("=" * 50)

        # 1. Fetch
        self._log("\n[1/7] 获取文章页面...")
        html = self._fetch(url)
        html_str = html.decode('utf-8', errors='ignore')
        self._log(f"  页面大小: {len(html_str):,} bytes")

        # 2. Extract
        self._log("\n[2/7] 解析文章内容...")
        data = self._extract_data(html_str)
        full_title = data["title"]
        nickname = data["nickname"]
        self._log(f"  标题: {full_title}")
        self._log(f"  公众号: {nickname}")

        if not data["content_html"]:
            self._log("[错误] 无法解析文章内容")
            return

        content_html = self._decode_content(data["content_html"])
        content_text = self._strip_html(content_html)
        self._log(f"  正文: {len(content_text)} 字符")

        # 3. Images
        self._log("\n[3/7] 提取图片...")
        images = self._extract_images(content_html)
        self._log(f"  找到 {len(images)} 张图片")

        # 4. Title & copy
        self._log("\n[4/7] 生成标题和文案...")
        project_name, design_concept = self._parse_title(full_title)
        folder_title, doc_title = self._gen_titles(project_name, design_concept, content_text)
        description = self._gen_description(content_text, design_concept, project_name)
        self._log(f"  文件夹标题: {folder_title}")
        self._log(f"  文档标题: {doc_title}")
        self._log(f"  文案: {len(description)}字")

        # 5. Hashtags
        self._log("\n[5/7] 生成话题标签...")
        hashtags = self._gen_tags(content_text, full_title)
        tag_str = " ".join(f"#{t}" for t in hashtags)
        self._log(f"  话题: {len(hashtags)}个")

        # 6. Download images
        self._log("\n[6/7] 下载图片...")
        seq = self._next_seq()
        folder_name = f"{seq:02d}-{folder_title}"
        project_dir = os.path.join(TARGET_BASE, folder_name)
        originals_dir = os.path.join(project_dir, "公众号原图")
        merge_dir = os.path.join(project_dir, "合并图片")
        os.makedirs(originals_dir, exist_ok=True)
        os.makedirs(merge_dir, exist_ok=True)

        img_paths = self._dl_images(images, originals_dir)
        self._log(f"  下载成功: {len(img_paths)} 张")

        # 7. Categorize & merge
        self._log("\n[7/7] 分类合并图片 (1080x1440)...")
        categorized = self._categorize(content_text, img_paths)
        for cat in ["建筑外观", "室内空间", "建筑细部", "分析图"]:
            n = len(categorized.get(cat, []))
            if n > 0:
                self._log(f"  {cat}: {n}张")
        n_merged = self._merge_all(categorized, merge_dir)
        self._log(f"  生成 {n_merged} 张合并图")

        # Save files
        with open(os.path.join(project_dir, "raw_content.txt"), 'w', encoding='utf-8') as f:
            f.write(content_text)

        md = self._build_md(url, full_title, doc_title, nickname, description, tag_str, img_paths, categorized, merge_dir)
        with open(os.path.join(project_dir, "公众号文案.md"), 'w', encoding='utf-8') as f:
            f.write(md)

        txt = self._build_txt(url, full_title, doc_title, nickname, description, tag_str, img_paths, categorized)
        with open(os.path.join(project_dir, "文案纯文本.txt"), 'w', encoding='utf-8') as f:
            f.write(txt)

        self.output_dir = project_dir

        self._log(f"\n{'=' * 50}")
        self._log(f"  [完成] 全部文件已生成！")
        self._log(f"{'=' * 50}")
        self._log(f"  文件夹: {folder_name}")
        self._log(f"  公众号文案.md      含标题/文案/话题/配图")
        self._log(f"  文案纯文本.txt     可直接复制发布")
        self._log(f"  raw_content.txt    原始内容备份")
        self._log(f"  公众号原图/         {len(img_paths)}张原图")
        self._log(f"  合并图片/           {n_merged}张1080x1440合并图")

        self.out_var.set(f"输出: {folder_name}")
        self.open_btn.configure(state='normal')

    # ============ HELPERS ============
    def _fetch(self, url):
        req = urllib.request.Request(url, headers={
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        })
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.read()

    def _extract_data(self, html_str):
        result = {"title": "", "nickname": "", "content_html": "", "cover_url": "", "desc": ""}

        m = re.search(r"var\s+msg_title\s*=\s*'([^']*)'", html_str)
        if m:
            result["title"] = m.group(1).strip()

        m = re.search(r'var\s+msg_cdn_url\s*=\s*"([^"]*)"', html_str)
        if m:
            result["cover_url"] = m.group(1).strip()

        m = re.search(r"var\s+msg_desc\s*=\s*'([^']*)'", html_str)
        if m:
            result["desc"] = m.group(1).strip()

        m = re.search(r"nick_name\s*:\s*'([^']*)'", html_str)
        if not m:
            m = re.search(r"var\s+nickname\s*=\s*'([^']*)'", html_str)
        if m:
            result["nickname"] = m.group(1).strip()

        m = re.search(r"content_noencode\s*:\s*'((?:[^'\\]|\\.)*)'", html_str)
        if m:
            result["content_html"] = m.group(1)
        else:
            idx = html_str.find("content_noencode")
            if idx > 0:
                colon = html_str.find(":", idx)
                sq = html_str.find("'", colon)
                if sq > 0:
                    i = sq + 1
                    while i < len(html_str):
                        if html_str[i] == '\\' and i + 1 < len(html_str):
                            i += 2
                            continue
                        if html_str[i] == "'":
                            result["content_html"] = html_str[sq+1:i]
                            break
                        i += 1
        return result

    def _decode_content(self, raw):
        result = bytearray()
        i = 0
        while i < len(raw):
            c = raw[i]
            if ord(c) > 127:
                result.extend(c.encode('utf-8'))
                i += 1
            elif c == '\\' and i + 3 < len(raw) and raw[i+1] == 'x':
                result.append(int(raw[i+2:i+4], 16))
                i += 4
            elif c == '\\' and i + 1 < len(raw):
                nxt = raw[i+1]
                if nxt == 'n': result.append(10)
                elif nxt == 't': result.append(9)
                elif nxt == 'r': result.append(13)
                elif nxt == "'": result.append(39)
                elif nxt == '"': result.append(34)
                elif nxt == '\\': result.append(92)
                else:
                    result.append(ord(c)); result.append(ord(nxt))
                i += 2
            else:
                result.append(ord(c))
                i += 1
        return bytes(result).decode('utf-8', errors='replace')

    def _strip_html(self, s):
        s = html_mod.unescape(s)
        for tag in ['br', 'p', 'div', 'section', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
            s = re.sub(rf'<{tag}[^>]*>', '\n', s)
            s = re.sub(rf'</{tag}>', '\n', s)
        s = re.sub(r'<[^>]+>', '', s)
        s = re.sub(r'&[a-z]+;', ' ', s)
        s = re.sub(r'&nbsp;', ' ', s)
        s = re.sub(r'\n\s*\n\s*\n+', '\n\n', s)
        s = re.sub(r'[ \t]+', ' ', s).strip()
        lines = [l.strip() for l in s.split('\n') if l.strip()]
        return '\n'.join(lines)

    def _extract_images(self, html_content):
        images = []
        for tag in re.finditer(r'<img\s+[^>]*?>', html_content, re.IGNORECASE):
            tag_str = tag.group(0)
            img_info = {}
            m = re.search(r'data-src\s*=\s*"([^"]*)"', tag_str)
            if not m:
                m = re.search(r'src\s*=\s*"([^"]*)"', tag_str)
            if m:
                img_info["url"] = m.group(1)
            m = re.search(r'data-ratio\s*=\s*"([^"]*)"', tag_str)
            if m:
                try:
                    img_info["ratio"] = float(m.group(1))
                except:
                    pass
            m = re.search(r'data-w\s*=\s*"([^"]*)"', tag_str)
            if m:
                try:
                    img_info["width"] = int(m.group(1))
                except:
                    pass
            if img_info.get("url"):
                images.append(img_info)
        return images

    def _dl_images(self, images, out_dir):
        downloaded = []
        for i, img_info in enumerate(images):
            url = img_info["url"]
            url = re.sub(r'/640\?', '/0?', url)
            url = re.sub(r'/300\?', '/0?', url)

            ext = os.path.splitext(url.split('?')[0])[1] or '.jpg'
            if ext not in ('.jpg', '.jpeg', '.png', '.gif', '.webp'):
                ext = '.jpg'
            fname = f"{i+1:03d}{ext}"
            fpath = os.path.join(out_dir, fname)

            if os.path.exists(fpath):
                downloaded.append(fpath)
                continue

            try:
                req = urllib.request.Request(url, headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                    "Referer": "https://mp.weixin.qq.com/",
                })
                with urllib.request.urlopen(req, timeout=30) as r:
                    img_data = r.read()
                with open(fpath, 'wb') as f:
                    f.write(img_data)
                downloaded.append(fpath)
                time.sleep(0.2)
            except Exception as e:
                self._log(f"  [跳过] {fname}: {e}")

            if (i + 1) % 15 == 0:
                self._log(f"  {i+1}/{len(images)}...")

        return downloaded

    def _next_seq(self):
        dirs = glob.glob(os.path.join(TARGET_BASE, "[0-9][0-9]-*"))
        nums = []
        for d in dirs:
            try:
                nums.append(int(os.path.basename(d)[:2]))
            except:
                pass
        return max(nums) + 1 if nums else 1

    # ============ TITLE & COPY ============
    def _parse_title(self, full_title):
        """Parse full title into project name and design concept"""
        title = full_title.strip()
        # Pattern: "设计公司 | 项目名——设计概念" or "项目名——设计概念"
        parts = title.split('|')
        if len(parts) >= 2:
            title = parts[-1].strip()
        else:
            title = parts[0].strip()

        if '——' in title:
            project, concept = title.split('——', 1)
            return project.strip(), concept.strip()
        if '：' in title:
            project, concept = title.split('：', 1)
            return project.strip(), concept.strip()
        return title, ""

    def _gen_titles(self, project_name, design_concept, content_text):
        """Generate folder title and document title"""
        # Folder title: 项目名｜设计特点 (keep short)
        if design_concept:
            concept_short = design_concept[:12] if len(design_concept) > 12 else design_concept
            folder_title = f"{project_name}｜{concept_short}"
        else:
            # Try to extract key concept from content
            folder_title = project_name[:20]

        # Truncate to reasonable length
        if len(folder_title) > 30:
            folder_title = folder_title[:29] + "…"

        # Document title: 设计概念：补充描述 (≤20字, no project name)
        if design_concept:
            # Extract key qualities from content for the subtitle part
            qualities = self._extract_qualities(content_text)
            if qualities:
                doc_title = f"{design_concept}：{qualities}"
            else:
                doc_title = design_concept
        else:
            doc_title = project_name[:20]

        # Ensure within 20 chars
        if len(doc_title) > 20:
            # Try to shorten while keeping format
            if '：' in doc_title:
                main, sub = doc_title.rsplit('：', 1)
                available = 19 - len(main)
                if available > 2:
                    doc_title = f"{main}：{sub[:available]}"
                else:
                    doc_title = main[:20]
            else:
                doc_title = doc_title[:19] + "…"

        return folder_title, doc_title

    def _extract_qualities(self, content_text):
        """Extract key design qualities from content for title subtitle"""
        quality_patterns = [
            (r'高端|奢居|豪宅|品质', "高端住宅设计"),
            (r'现代|当代|时尚|简洁', "现代简约设计"),
            (r'传统|文化|东方|中式|新中式', "东方美学设计"),
            (r'自然|景观|园林|生态|绿色', "自然共生设计"),
            (r'光|光影|阳光|采光', "光影美学空间"),
            (r'石材|金属|玻璃|材质|材料', "材质美学表达"),
            (r'空间|院落|庭院|天井', "空间秩序重构"),
            (r'改造|更新|重塑|新生', "存量焕新设计"),
        ]
        for pattern, label in quality_patterns:
            if re.search(pattern, content_text):
                return label
        return ""

    def _gen_description(self, content_text, design_concept, project_name):
        """Generate design-focused copy ≤800 chars"""
        cn_paras = []
        for line in content_text.split('\n'):
            line = line.strip()
            cn_chars = len(re.findall(r'[一-鿿]', line))
            if cn_chars > 25 and cn_chars / max(len(line), 1) > 0.35:
                if not re.match(r'^[▼▲©0123456789]|项目名称|设计方|摄影|面积|年份|版权|免责|CHAPTER|微信|关注', line):
                    cn_paras.append(line)

        # Build structured copy
        parts = []
        total = 0

        # Hook: design concept opening
        if design_concept:
            hook = f"「{design_concept}」——这不仅是一个设计命题，更是对当代人居美学的深度回应。"
            parts.append(hook)
            total += len(hook)

        # Body paragraphs
        for p in cn_paras:
            if total + len(p) > MAX_COPY_CHARS - 20:
                remaining = MAX_COPY_CHARS - total - 20
                if remaining > 40:
                    parts.append(p[:remaining] + "…")
                break
            parts.append(p)
            total += len(p) + 2

        if len(parts) <= 1:
            parts.append(f"该项目以独特的设计语言诠释了当代建筑的审美追求。\n\n[请根据 raw_content.txt 中的完整内容编辑优化此文案]")

        return '\n\n'.join(parts)

    # ============ HASHTAGS ============
    def _gen_tags(self, text, title):
        tags = list(BASE_TAGS)
        combined = (text + " " + title).lower()
        for keywords, new_tags in TAG_RULES:
            if any(kw.lower() in combined for kw in keywords):
                for t in new_tags:
                    if t not in tags:
                        tags.append(t)

        # Add more padding to reach 30-50 range
        for p in PADDING_TAGS:
            if p not in tags:
                tags.append(p)

        # Target ~40 tags
        if len(tags) > 50:
            tags = tags[:50]
        return tags

    # ============ IMAGE CATEGORIZE & MERGE ============
    def _categorize(self, text, img_paths):
        """Categorize images by type using keyword + positional heuristics"""
        result = {"建筑外观": [], "建筑细部": [], "室内空间": [], "分析图": []}
        sorted_paths = sorted(img_paths, key=lambda p: int(re.search(r'(\d+)', os.path.basename(p)).group(1)) if re.search(r'(\d+)', os.path.basename(p)) else 0)

        # Count keyword matches per category to determine rough distribution
        cat_scores = {}
        for cat, kws in CAT_KW.items():
            cat_scores[cat] = sum(1 for kw in kws if kw in text)

        total_images = len(sorted_paths)
        # If we can't determine from text, use positional fallback
        if sum(cat_scores.values()) == 0 or total_images <= 0:
            for path in sorted_paths:
                fname = os.path.basename(path)
                try:
                    num = int(re.search(r'(\d+)', fname).group(1))
                except:
                    num = 0

                if num <= 12:
                    result["建筑外观"].append(path)
                elif num <= 24:
                    result["室内空间"].append(path)
                elif num <= 33:
                    result["建筑细部"].append(path)
                else:
                    result["分析图"].append(path)
        else:
            # Proportional assignment based on total images
            # Architecture articles typically: 30% exterior, 30% interior, 20% detail, 20% drawings
            n_exterior = max(1, total_images * 3 // 10)
            n_interior = max(1, total_images * 3 // 10)
            n_detail = max(1, total_images * 2 // 10)
            # rest go to drawings

            for i, path in enumerate(sorted_paths):
                if i < n_exterior:
                    result["建筑外观"].append(path)
                elif i < n_exterior + n_interior:
                    result["室内空间"].append(path)
                elif i < n_exterior + n_interior + n_detail:
                    result["建筑细部"].append(path)
                else:
                    result["分析图"].append(path)

        return result

    def _merge_all(self, categorized, out_dir):
        idx = 1
        prefixes = {"建筑外观": "外观", "建筑细部": "细部", "室内空间": "室内", "分析图": "分析"}

        for cat in ["建筑外观", "室内空间", "建筑细部", "分析图"]:
            items = categorized.get(cat, [])
            if not items:
                continue
            pfx = prefixes[cat]
            for i in range(0, len(items), 2):
                if i + 1 < len(items):
                    self._merge2(items[i], items[i+1], os.path.join(out_dir, f"{idx:02d}-{pfx}-合并.jpg"))
                else:
                    self._merge1(items[i], os.path.join(out_dir, f"{idx:02d}-{pfx}-单张.jpg"))
                idx += 1
        return idx - 1

    def _merge2(self, p1, p2, out):
        a = Image.open(p1).convert('RGB')
        b = Image.open(p2).convert('RGB')
        canvas = Image.new('RGB', (CANVAS_W, CANVAS_H), MERGE_BG)
        half = (CANVAS_H - MERGE_GAP) // 2

        for idx, img in enumerate([a, b]):
            r = img.width / img.height
            sr = CANVAS_W / half
            if r > sr:
                nh, nw = half, int(half * r)
            else:
                nw, nh = CANVAS_W, int(CANVAS_W / r)
            rs = img.resize((nw, nh), Image.LANCZOS)
            cx, cy = (nw - CANVAS_W) // 2, (nh - half) // 2
            crop = rs.crop((cx, cy, cx + CANVAS_W, cy + half))
            canvas.paste(crop, (0, 0 if idx == 0 else half + MERGE_GAP))

        canvas.save(out, 'JPEG', quality=92)

    def _merge1(self, p, out):
        img = Image.open(p).convert('RGB')
        canvas = Image.new('RGB', (CANVAS_W, CANVAS_H), MERGE_BG)
        r = img.width / img.height
        sr = CANVAS_W / CANVAS_H
        if r > sr:
            nh, nw = CANVAS_H, int(CANVAS_H * r)
        else:
            nw, nh = CANVAS_W, int(CANVAS_W / r)
        rs = img.resize((nw, nh), Image.LANCZOS)
        cx, cy = (nw - CANVAS_W) // 2, (nh - CANVAS_H) // 2
        crop = rs.crop((cx, cy, cx + CANVAS_W, cy + CANVAS_H))
        canvas.paste(crop, (0, 0))
        canvas.save(out, 'JPEG', quality=92)

    # ============ OUTPUT FILES ============
    def _build_md(self, url, full_title, doc_title, nickname, desc, tags, imgs, categorized, merge_dir):
        merge_files = sorted(os.listdir(merge_dir)) if os.path.exists(merge_dir) else []
        merge_list = '\n'.join(f"- {f}" for f in merge_files)

        return f"""---
来源: 微信公众号
原始链接: {url}
公众号: {nickname}
整理日期: {time.strftime('%Y-%m-%d')}
---

# 【{doc_title}】

## 项目信息
- **原标题**: {full_title}
- **来源公众号**: {nickname}
- **原始链接**: {url}

---

## 正文（800字以内）

{desc}

---

## 推荐话题（{len(tags.split())}个）

{tags}

---

## 图片清单

### 公众号原图（{len(imgs)}张）
所有图片保存在 `公众号原图/` 文件夹内。

### 合并图片（{len(merge_files)}张，1080x1440）
{merge_list}

### 分类统计
- 建筑外观: {len(categorized.get('建筑外观', []))}张
- 室内空间: {len(categorized.get('室内空间', []))}张
- 建筑细部: {len(categorized.get('建筑细部', []))}张
- 分析图: {len(categorized.get('分析图', []))}张
"""

    def _build_txt(self, url, full_title, doc_title, nickname, desc, tags, imgs, categorized):
        return f"""标题: {doc_title}
原标题: {full_title}
来源公众号: {nickname}
链接: {url}

---

{desc}

---

话题标签（{len(tags.split())}个）:
{tags}

---

图片统计:
- 公众号原图: {len(imgs)}张
- 合并图片: 1080x1440画布，两两合并
  建筑外观: {len(categorized.get('建筑外观', []))}张
  室内空间: {len(categorized.get('室内空间', []))}张
  建筑细部: {len(categorized.get('建筑细部', []))}张
  分析图: {len(categorized.get('分析图', []))}张

---
原始内容已保存至: raw_content.txt
"""


# ============ ENTRY ============
if __name__ == "__main__":
    _boot("Creating tkinter root window...")
    root = tk.Tk()
    _boot("tk.Tk() succeeded")
    WechatApp(root)
    _boot("WechatApp initialized, entering mainloop")
    root.mainloop()
    _boot("mainloop exited")
