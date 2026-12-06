# -*- coding: utf-8 -*-
"""把 D:\\录音纪要\\_整理 的 markdown 解析成 data.js"""
import json, re, pathlib

SRC = pathlib.Path(r"D:\录音纪要\_整理")
OUT = pathlib.Path(__file__).parent / "data.js"

SUBJECTS = [
    dict(id="jpx", name="人体解剖学", short="解剖", color="#e05b5b",
         exam="闭卷 · 简答 40 分 · 案例 20 分", note="01_人体解剖学.md",
         recite="背诵_解剖.md", quiz="题库_解剖.md",
         tip="简答不划重点，表格直接背"),
    dict(id="ggjr", name="骨骼肌肉功能解剖", short="骨骼肌肉", color="#ef8a3c",
         exam="抽题实操 + 机考客观题", note="02_骨骼肌肉功能解剖.md",
         recite="背诵_骨骼肌肉.md", quiz="题库_骨骼肌肉.md",
         tip="实操先摸先说；客观题按 16 个模块刷"),
    dict(id="slx", name="生理学", short="生理", color="#8f6ee0",
         exam="期末 70% · 59 分不提分", note="03_生理学.md",
         recite="背诵_生理.md", quiz="题库_生理.md",
         tip="数字题多，先背数字速记页"),
    dict(id="kf", name="康复医学导论", short="康复", color="#22a06b",
         exam="平时 50% + 期末 50%", note="04_康复医学导论.md",
         recite="背诵_康复.md", quiz="题库_康复.md",
         tip="ICF / 三级预防 / 社区康复是必考"),
    dict(id="sz", name="思想政治理论", short="思政", color="#4a6fa5",
         exam="机考 · 单选 / 多选 / 判断", note="05_思政.md",
         recite="背诵_思政.md", quiz="题库_思政.md",
         tip="先背两个期中大题，作业 12/20 截止"),
    dict(id="ggk", name="英语 · 生涯 · 心理", short="公共课", color="#2196a8",
         exam="英语过程性 80% + 期末 20%", note="06_公共课(英语·生涯·心理).md",
         recite="背诵_公共课.md", quiz="题库_公共课.md",
         tip="作业做完基本稳，语法点少量"),
]


# 卡片增强：按题干精确匹配，补充图片 / 考点 / 解析 / 出处
# 解剖图裁剪自《人体解剖学（系统解剖学）》教材；心电图教材未收录，用自绘 SVG 占位
JPX_SRC = "《人体解剖学（系统解剖学）》"

MEDIA = {
    "jpx": {
        "胸骨角平对第几肋": dict(
            img="img/sternum-angle.jpg",
            tag="胸部骨性标志",
            a="胸骨角是胸骨柄与胸骨体的连接处，向前微凸。其两侧平对第 2 肋软骨，是临床计数肋和肋间隙的起点。",
            src=JPX_SRC + "躯干骨 · 胸骨",
        ),
        "下列关节中,具有关节唇的是": dict(
            img="img/fig-labrum.jpg",
            tag="关节辅助结构",
            a="关节唇是附着于关节窝周缘的纤维软骨环，可加深关节窝、增加稳定性。肩关节（肩胛骨关节盂周缘）和髋关节（髋臼周缘）才有；膝、肘、腕、踝都没有，题图即肩关节冠状切面。",
            src=JPX_SRC + "关节学 · 肩关节",
        ),
        "膝关节特有的辅助结构是": dict(
            img="img/fig-meniscus.jpg",
            tag="膝关节辅助结构",
            a="半月板是膝关节腔内的两片纤维软骨：内侧半月板呈 C 形、外侧呈 O 形，可缓冲压力、增加关节契合度。交叉韧带、关节唇都不是膝关节\"特有\"的。",
            src=JPX_SRC + "关节学 · 膝关节",
        ),
        "男性骨盆与女性骨盆相比": dict(
            img="img/fig-pelvis.jpg",
            tag="骨盆性别差异",
            a="男性骨盆窄而长、盆腔呈漏斗形、耻骨下角约 70°~75°；女性骨盆宽而短、盆腔呈圆桶形、耻骨下角约 90°~100°，以容纳分娩。",
            src=JPX_SRC + "躯干骨 · 骨盆",
        ),
        "脊柱生理弯曲中,凸向前的是": dict(
            img="img/fig-spine.jpg",
            tag="脊柱生理弯曲",
            a="成人脊柱有四个生理弯曲：颈曲、腰曲凸向前；胸曲、骶曲凸向后。颈曲于幼儿抬头时形成、腰曲于学步时形成，都是后天发育出来的。",
            src=JPX_SRC + "躯干骨 · 脊柱",
        ),
        "臀大肌注射的安全区是臀部": dict(
            img="img/fig-gluteus.jpg",
            tag="臀大肌注射区",
            a="臀部外上 1/4 区（十字法）或髂前上棘-尾骨连线外 1/3（联线法）无大神经血管，可安全注射；内下方有坐骨神经，误伤可致足下垂。",
            src=JPX_SRC + "肌学 · 臀大肌",
        ),
        "阑尾的体表投影在": dict(
            img="img/fig-cecum.jpg",
            tag="阑尾体表投影",
            a="麦氏点：脐与右髂前上棘连线的中外 1/3 交点，是阑尾根部（盲肠后方回肠末端处）的体表投影，也是阑尾炎压痛的标志点。",
            src=JPX_SRC + "消化系统 · 盲肠与阑尾",
        ),
        "人体最大的消化腺是": dict(
            img="img/fig-liver.jpg",
            tag="消化腺 · 肝",
            a="肝是人体最大的消化腺，也是最大的实质性器官，分泌胆汁帮助脂肪消化；腮腺是最大的唾液腺，胰是兼具外分泌和内分泌的腺体。",
            src=JPX_SRC + "消化系统 · 肝",
        ),
        "鼻出血好发部位是": dict(
            img="img/fig-nasal.jpg",
            tag="鼻出血 · Little 区",
            a="鼻中隔前下部黏膜较薄、血管丛（Kiesselbach 区/Little 区）丰富且表浅，是鼻出血最常见部位，压迫鼻翼即可止血；题图为鼻腔外侧壁，对侧即鼻中隔。",
            src=JPX_SRC + "呼吸系统 · 鼻腔",
        ),
        "喉的最狭窄处在": dict(
            img="img/fig-larynx.jpg",
            tag="喉腔分部",
            a="喉腔由前庭裂与声门裂分为喉前庭、喉中间腔、声门下腔。声门裂（两侧声襞之间）是最狭窄处，也是异物嵌顿和气管插管最需通过的位置。",
            src=JPX_SRC + "呼吸系统 · 喉",
        ),
        "异物最容易进入": dict(
            img="img/fig-bronchus.jpg",
            tag="支气管异物",
            a="右主支气管比左侧粗、短且走向陡直（与气管几成垂直），异物、坠入性液体和痰液多进入右侧。气管插管、支气管镜检查时都要注意。",
            src=JPX_SRC + "呼吸系统 · 气管与支气管",
        ),
        "胸膜腔的最低点是": dict(
            img="img/fig-pleura.jpg",
            tag="胸膜腔",
            a="胸膜腔是壁胸膜与脏胸膜围成的封闭负压腔隙。肋膈隐窝位于肋胸膜与膈胸膜转折处，位置最低，是胸膜炎积液的首先积聚处；题图中标注的\"肋膈隐窝\"即为该结构。",
            src=JPX_SRC + "呼吸系统 · 纵隔与胸膜",
        ),
        "肾门内的腔隙称为": dict(
            img="img/fig-kidney.jpg",
            tag="肾窦",
            a="肾门向内凹陷形成的腔隙叫肾窦，内含肾小盏、肾大盏、肾盂、肾血管和脂肪组织。肾盂是肾窦内最膨大的漏斗状结构，出肾门后续为输尿管。",
            src=JPX_SRC + "泌尿系统 · 肾",
        ),
        "膀胱三角的特点是": dict(
            img="img/fig-bladder.jpg",
            tag="膀胱三角",
            a="膀胱三角位于膀胱底内面，介于两侧输尿管口与尿道内口之间；此区黏膜无皱襞、始终光滑，是膀胱肿瘤和结核的好发部位。题图为男性膀胱冠状切面。",
            src=JPX_SRC + "泌尿系统 · 膀胱",
        ),
        "剖宫产切口常选在": dict(
            img="img/fig-uterus.jpg",
            tag="子宫分部",
            a="子宫分底、体、颈三部，体与颈之间的狭窄部分为子宫峡，非孕时长约 1cm；妊娠后峡部逐渐伸展变薄，到末期长 7~11cm，成为子宫下段，剖宫产常在此切开。",
            src=JPX_SRC + "女性生殖系统 · 子宫",
        ),
        "维持子宫前倾的韧带是": dict(
            img="img/fig-uterus.jpg",
            tag="子宫固定装置",
            a="子宫圆韧带起自子宫角前方，经腹股沟管止于大阴唇皮下，牵引子宫维持前倾；骶子宫韧带维持前屈，阔韧带维持正中位，主韧带防止子宫下垂。",
            src=JPX_SRC + "女性生殖系统 · 子宫",
        ),
        "肝门静脉的血液约占入肝血流量的": dict(
            img="img/fig-portal.jpg",
            tag="门静脉系统",
            a="入肝血流约 70% 来自肝门静脉（运送来自胃肠道的营养和毒素），约 30% 来自肝动脉。门静脉主干由肠系膜上静脉与脾静脉汇合而成。",
            src=JPX_SRC + "脉管系统 · 门静脉",
        ),
        "收集全身 3/4 淋巴液的淋巴导管是": dict(
            img="img/fig-thoracic-duct.jpg",
            tag="淋巴导管",
            a="胸导管是全身最大的淋巴管，起于乳糜池，注入左静脉角，收集下半身及左上半身的淋巴，约占全身 3/4；右淋巴导管只收集右上半身 1/4。",
            src=JPX_SRC + "淋巴系统 · 胸导管",
        ),
    },
    "ggjr": {
        "A1 肩胛骨下角": dict(img="img/fig-scapula-back.jpg", tag="肩胛骨骨性标志",
            src=JPX_SRC + "上肢骨 · 肩胛骨后面观"),
        "A2 肩胛骨内侧缘": dict(img="img/fig-scapula-back.jpg", tag="肩胛骨骨性标志",
            src=JPX_SRC + "上肢骨 · 肩胛骨后面观"),
        "A3 肩胛骨上角": dict(img="img/fig-scapula-back.jpg", tag="肩胛骨骨性标志",
            src=JPX_SRC + "上肢骨 · 肩胛骨后面观"),
        "A4 肩胛冈": dict(
            img="img/scapula-spine.jpg",
            tag="肩胛骨骨性标志",
            a="肩胛冈为肩胛骨后面横向的骨嵴，内侧端延续为上缘，外侧端终于肩峰。体表可沿肩胛骨背面自上而下摸到这条横嵴。",
            src=JPX_SRC + "上肢骨 · 肩胛骨后面观",
        ),
        "A5 肩峰": dict(img="img/fig-scapula-back.jpg", tag="肩胛骨骨性标志",
            src=JPX_SRC + "上肢骨 · 肩胛骨后面观"),
        "A6 喙突": dict(img="img/fig-scapula-back.jpg", tag="肩胛骨骨性标志",
            src=JPX_SRC + "上肢骨 · 肩胛骨后面观"),
        "A11 尺骨鹰嘴": dict(img="img/fig-radius-ulna.jpg", tag="前臂骨骨性标志",
            src=JPX_SRC + "上肢骨 · 桡骨和尺骨"),
        "A12 桡骨茎突": dict(img="img/fig-radius-ulna.jpg", tag="前臂骨骨性标志",
            src=JPX_SRC + "上肢骨 · 桡骨和尺骨"),
        "A13 手舟骨": dict(img="img/fig-hand.jpg", tag="腕骨骨性标志",
            src=JPX_SRC + "上肢骨 · 手骨掌面观"),
        "A14 豌豆骨": dict(img="img/fig-hand.jpg", tag="腕骨骨性标志",
            src=JPX_SRC + "上肢骨 · 手骨掌面观"),
        "A15 头状骨": dict(img="img/fig-hand.jpg", tag="腕骨骨性标志",
            src=JPX_SRC + "上肢骨 · 手骨掌面观"),
        "A16 髂前上棘": dict(img="img/fig-hipbone.jpg", tag="髋骨骨性标志",
            src=JPX_SRC + "下肢骨 · 髋骨外面观"),
        "A17 髂嵴": dict(img="img/fig-hipbone.jpg", tag="髋骨骨性标志",
            src=JPX_SRC + "下肢骨 · 髋骨外面观"),
        "A18 髌骨": dict(img="img/fig-knee-front.jpg", tag="膝前骨性标志",
            src=JPX_SRC + "关节学 · 膝关节"),
        "A19 胫骨粗隆": dict(img="img/fig-tibia-fibula.jpg", tag="胫腓骨骨性标志",
            src=JPX_SRC + "下肢骨 · 胫骨和腓骨"),
        "A20 内踝/外踝": dict(img="img/fig-tibia-fibula.jpg", tag="胫腓骨骨性标志",
            src=JPX_SRC + "下肢骨 · 胫骨和腓骨"),
        "B6 **胸大肌**": dict(img="img/fig-deltoid.jpg", tag="胸带肌",
            src=JPX_SRC + "肌学 · 三角肌区和肩胛区"),
        "B7 **三角肌 前束**": dict(img="img/fig-deltoid.jpg", tag="三角肌",
            src=JPX_SRC + "肌学 · 三角肌区和肩胛区"),
        "B8 **三角肌 中束**": dict(img="img/fig-deltoid.jpg", tag="三角肌",
            src=JPX_SRC + "肌学 · 三角肌区和肩胛区"),
        "B9 **三角肌 后束**": dict(img="img/fig-deltoid.jpg", tag="三角肌",
            src=JPX_SRC + "肌学 · 三角肌区和肩胛区"),
        "B15 **肩胛下肌**": dict(img="img/fig-scapula-front.jpg", tag="肩袖 · 肩胛下肌",
            src=JPX_SRC + "上肢骨 · 肩胛骨前面观"),
    },
    "slx": {
        "心电图上 QRS 波群代表": dict(
            img="img/ecg-qrs.svg",
            tag="心电图波形",
            ans="B",
            a="QRS 波群对应心室肌去极化（除极），代表心室开始收缩；T 波才是心室复极化。P 波为心房去极化。",
            src="《生理学》血液循环 · 心电图",
        ),
        "内环境是指": dict(
            img="img/fig-slx-bodyfluid.jpg", tag="体液分布 · 内环境",
            a="内环境即细胞外液（约占体重 20%），包括血浆、组织液和淋巴液；细胞内液（约 40%）在细胞膜以内，不属于内环境。题图即体液→细胞内液 2/3、细胞外液 1/3 的分布。",
            src="生理学 · 绪论 · 内环境与稳态"),
        "维持内环境稳态主要依靠": dict(
            img="img/fig-slx-feedback.jpg", tag="负反馈调节",
            a="体内多数稳态（体温、血压、血糖、pH）靠负反馈维持：受控部分的反馈信息使控制部分活动减弱，把偏离的变量拉回调定点。正反馈（分娩、凝血、排尿反射）反而使偏离加剧、过程加速。",
            src="生理学 · 绪论 · 人体功能的调节"),
        "体液约占体重的 ________,其中细胞外液占 ________。": dict(
            img="img/fig-slx-bodyfluid.jpg", tag="体液分布",
            a="体液约占体重 60%：细胞内液约 40%、细胞外液约 20%；细胞外液又分血浆（约 5%）和组织液（约 15%），淋巴液量很少。",
            src="生理学 · 绪论 · 内环境与稳态"),
        "动作电位的去极相主要由哪种离子内流引起": dict(
            img="img/fig-slx-ap.jpg", tag="动作电位分期",
            a="去极化（上升支）由电压门控 Na⁺ 通道开放、Na⁺ 内流形成；复极化由 K⁺ 外流形成；静息电位主要靠 K⁺ 外流维持。图中有髓神经纤维动作电位：去极化→超射→复极化→负后电位→正后电位。",
            src="生理学 · 细胞的基本功能 · 动作电位"),
        "静息电位的形成主要由于": dict(
            img="img/fig-slx-ap.jpg", tag="静息电位 · K⁺ 外流",
            a="静息时膜对 K⁺ 通透性最高，K⁺ 顺浓度梯度外流并在膜内留下负电荷，形成外正内负的静息电位（神经细胞约 −70 mV）。",
            src="生理学 · 细胞的基本功能 · 静息电位"),
        "静息电位膜内外电位分布是 ________,其产生主要由于 ________ 外流。": dict(
            img="img/fig-slx-ap.jpg", tag="静息电位与动作电位",
            a="静息电位为内负外正，主要由 K⁺ 外流形成；动作电位去极相由 Na⁺ 内流形成、复极相由 K⁺ 外流形成。",
            src="生理学 · 细胞的基本功能 · 生物电现象"),
        "简述动作电位与静息电位的离子机制及膜电位特点。": dict(
            img="img/fig-slx-ap.jpg", tag="生物电现象的离子机制",
            src="生理学 · 细胞的基本功能 · 生物电现象"),
        "神经-肌肉接头处释放的递质是": dict(
            img="img/fig-slx-nmj.jpg", tag="神经-肌接头 · ACh",
            a="运动神经末梢兴奋→Ca²⁺ 内流→突触小泡与前膜融合、胞吐释放 ACh→ACh 结合终板膜 N₂ 受体→Na⁺ 内流产生终板电位。ACh 随后被胆碱酯酶迅速水解，保证一次冲动只引起一次收缩。",
            src="生理学 · 细胞的基本功能 · 神经-肌接头"),
        "终板膜上的受体是": dict(
            img="img/fig-slx-nmj.jpg", tag="N₂ 胆碱能受体",
            a="骨骼肌终板膜上是 N₂ 型（烟碱型）胆碱受体，属化学门控通道；ACh 结合后 Na⁺ 内流、K⁺ 外流，净效应为 Na⁺ 内流去极化。",
            src="生理学 · 细胞的基本功能 · 神经-肌接头"),
        "简述神经-肌肉接头兴奋传递的过程(4 步),并说明 ACh 为什么需要被迅速水解。": dict(
            img="img/fig-slx-nmj.jpg", tag="神经-肌接头传递过程",
            src="生理学 · 细胞的基本功能 · 神经-肌接头"),
        "兴奋-收缩耦联的耦联因子是": dict(
            img="img/fig-slx-sarcomere.jpg", tag="肌小节 · 肌丝滑行",
            a="耦联因子是 Ca²⁺：动作电位经 T 管传至终池→肌浆网释放 Ca²⁺→Ca²⁺ 与肌钙蛋白结合、原肌球蛋白移位暴露横桥结合位点→横桥摆动牵拉细肌丝向 M 线滑行→肌小节缩短。",
            src="生理学 · 细胞的基本功能 · 肌丝滑行"),
        "肌小节是相邻两条 ________ 之间的结构;细肌丝是否暴露结合位点由 ________ 浓度决定。": dict(
            img="img/fig-slx-sarcomere.jpg", tag="肌小节的结构",
            a="肌小节是相邻两条 Z 线之间的结构；静息时原肌球蛋白遮盖结合位点，Ca²⁺ 与肌钙蛋白结合后使其移位、暴露结合位点，横桥才能与肌动蛋白结合。",
            src="生理学 · 细胞的基本功能 · 肌丝滑行"),
        "提重物后缓慢放下,此时肌肉进行的是": dict(
            img="img/fig-slx-contraction.jpg", tag="肌肉收缩形式",
            a="肌肉收缩时长度缩短为向心（缩短）收缩；肌肉被拉长而张力增大为离心（拉长）收缩——缓慢放下重物时肌肉边收缩边被拉长，属离心收缩；等长收缩长度不变（如维持姿势）。",
            src="生理学 · 细胞的基本功能 · 肌肉收缩形式"),
        "白细胞中数量最多、吞噬能力最强的是": dict(
            img="img/fig-slx-bloodcells.jpg", tag="血细胞形态",
            a="中性粒细胞占白细胞 50%~70%，数量最多，变形运动和吞噬能力最强，是急性化脓性感染时的主要吞噬细胞。",
            src="生理学 · 血液 · 血细胞的形态与功能"),
        "下列不是完整细胞的是": dict(
            img="img/fig-slx-bloodcells.jpg", tag="血细胞的形态",
            a="成熟红细胞无核无细胞器，血小板是巨核细胞胞质脱落的细胞质碎片——二者都不是完整细胞；白细胞有核、结构完整。",
            src="生理学 · 血液 · 血细胞的形态与功能"),
        "生理性止血包括血管收缩、________ 和 ________ 三个步骤。": dict(
            img="img/fig-slx-hemostasis.jpg", tag="生理性止血过程",
            a="三步：①血管收缩（反射性收缩 + 5-HT、TXA₂）；②血小板黏附、聚集形成血小板止血栓（初步止血）；③血液凝固形成纤维蛋白网，与血细胞共同构成血凝块（二期止血）。",
            src="生理学 · 血液 · 生理性止血"),
        "简述凝血因子中哪些需要维生素 K,缺乏时会出现什么临床表现。": dict(
            img="img/fig-slx-hemostasis.jpg", tag="凝血系统",
            src="生理学 · 血液 · 凝血因子"),
        "第一心音的产生主要由于": dict(
            img="img/fig-slx-cardiac-cycle.jpg", tag="心动周期 · 心音",
            a="第一心音发生在心室收缩期开始时，主要由房室瓣（二尖瓣、三尖瓣）关闭及心室肌收缩引起血流冲击所致，标志心室收缩开始；第二心音由半月瓣关闭引起，标志心室舒张开始。",
            src="生理学 · 血液循环 · 心动周期与心音"),
        "简述心脏一次心动周期(0.8s)的收缩期和舒张期各时相及其时间。": dict(
            img="img/fig-slx-cardiac-cycle.jpg", tag="心动周期各时相",
            src="生理学 · 血液循环 · 心动周期"),
        "窦房结的自律性约为": dict(
            img="img/fig-slx-conduction.jpg", tag="心脏传导系统",
            a="窦房结 P 细胞 4 期自动去极化最快、自律性最高，约 100 次/分（整体受迷走张力抑制，安静时约 60~100 次/分）；房室交界约 50 次/分、浦肯野纤维约 25 次/分。窦房结是正常起搏点。",
            src="生理学 · 血液循环 · 心脏的传导系统"),
        "心肌细胞中起正常起搏作用的是 ________,它有 ________ 现象(指传导慢),可保证心房先于心室收缩。": dict(
            img="img/fig-slx-conduction.jpg", tag="起搏点与房室延搁",
            a="正常起搏点是窦房结；冲动经房室交界传导最慢（约 0.1 s），称为房室延搁，保证心房收缩完毕后心室才收缩。",
            src="生理学 · 血液循环 · 心脏的传导系统"),
        "按功能分类,承担\"物质交换\"的血管是": dict(
            img="img/fig-slx-vessels.jpg", tag="血管的功能分类",
            a="毛细血管壁仅由单层内皮细胞构成、通透性最大，是血液与组织液进行物质交换的场所（交换血管）；大动脉是弹性贮器血管，小动脉和微动脉是阻力血管，静脉是容量血管。",
            src="生理学 · 血液循环 · 血管的功能分类"),
        "简述按功能分类的五类血管及其代表血管。": dict(
            img="img/fig-slx-vessels.jpg", tag="五类血管",
            src="生理学 · 血液循环 · 血管的功能分类"),
        "正常成年人的收缩压范围是": dict(
            img="img/fig-slx-bp.jpg", tag="动脉血压",
            a="正常成人安静时收缩压 100~120 mmHg、舒张压 60~80 mmHg、脉压 30~40 mmHg。血压沿动脉→毛细血管逐渐降低，到静脉已很低。",
            src="生理学 · 血液循环 · 动脉血压"),
        "血液在血管内流动时对血管壁的侧压力称为 ________。": dict(
            img="img/fig-slx-bp.jpg", tag="动脉血压的形成",
            a="血压是血液对血管壁的侧压力（单位换算：1 mmHg = 0.133 kPa）。形成需三个条件：循环系统内有足够的血液充盈、心脏射血提供动力、外周阻力使血流受阻。",
            src="生理学 · 血液循环 · 动脉血压"),
        "微循环三条通路中,进行物质交换的是 ________ 通路。": dict(
            img="img/fig-slx-microcirculation.jpg", tag="微循环的三条通路",
            a="迂回（营养）通路：微动脉→后微动脉→毛细血管前括约肌→真毛细血管网→微静脉，血流慢、交换面积大，物质交换主要在此进行；直捷通路使血液快速回心；动-静脉短路参与体温调节。",
            src="生理学 · 血液循环 · 微循环"),
        "血浆渗透压包括晶体渗透压和 ________ 渗透压,后者主要由 ________ 产生。": dict(
            img="img/fig-slx-osmotic.jpg", tag="血浆渗透压",
            a="血浆渗透压由晶体渗透压（占 99.6%，主要由 NaCl 形成，维持细胞内外水平衡）和胶体渗透压（由血浆蛋白主要是白蛋白形成，维持血管内外水平衡、保持血容量）组成。",
            src="生理学 · 血液 · 血浆渗透压"),
    },
    "ggk": {
        "心理活动的物质基础是": dict(
            img="img/fig-ggk-brain.jpg", tag="大脑分区",
            a="心理活动的物质基础是大脑。大脑皮层各区分工不同：额叶主运动与高级认知，布罗卡区主管运动性语言，韦尼克区主管感觉性语言，颞叶管听觉与记忆，枕叶管视觉。",
            src="大学生心理健康 · 大脑与心理",
        ),
        "布洛卡区负责": dict(
            img="img/fig-ggk-brain.jpg", tag="布洛卡区 · 运动性语言",
            a="布洛卡区在额下回后部，是运动性语言中枢，负责把要说的话组织成可发音的运动程序；受损则能理解、却说不流利（运动性失语）。",
            src="大学生心理健康 · 大脑与心理",
        ),
        "韦尼克区负责": dict(
            img="img/fig-ggk-brain.jpg", tag="韦尼克区 · 感觉性语言",
            a="韦尼克区在颞上回后部，是感觉性语言中枢，负责理解听到和看到的语言；受损则话说得流畅却答非所问、听不懂别人的话（感觉性失语）。",
            src="大学生心理健康 · 大脑与心理",
        ),
        "舒伯生涯发展理论把人生分为几个阶段": dict(
            img="img/fig-ggk-rainbow.jpg", tag="舒伯生涯彩虹图",
            a="舒伯把生涯分为成长、探索、建立、维持、退出五个阶段；同一个人在同一时期还扮演子女、学生、公民、工作者、持家者等多重角色，各角色比重随年龄变化——这就是生涯彩虹图。",
            src="职业生涯规划 · 舒伯生涯发展理论",
        ),
        "霍兰德理论中的 R 代表": dict(
            img="img/fig-ggk-holland.jpg", tag="霍兰德六边形",
            a="霍兰德把职业兴趣分为六型，代号 RIASEC：R 现实型（实用型，爱和机器、工具打交道）、I 研究型、A 艺术型、S 社会型、E 企业型、C 常规型。六边形上相邻类型特质相近、相对类型特质几乎相反。",
            src="职业生涯规划 · 霍兰德职业兴趣理论",
        ),
        "霍兰德六边形中,相对的类型": dict(
            img="img/fig-ggk-holland.jpg", tag="霍兰德六边形 · 相邻与相对",
            a="六边形上相邻的类型特质相似、容易互相迁移；相对（对角）的类型特质几乎相反，如 R 现实型对 S 社会型。",
            src="职业生涯规划 · 霍兰德职业兴趣理论",
        ),
        "心理学中气质分类的两个维度是": dict(
            img="img/fig-ggk-temperament.jpg", tag="气质四类型",
            a="气质的传统分类按两个维度：内向/外向 × 情绪稳定/不稳定，交叉出四种——多血质（外向稳定）、胆汁质（外向不稳定）、粘液质（内向稳定）、抑郁质（内向不稳定）。",
            src="大学生心理健康 · 气质",
        ),
        "下列属于抑郁质典型特点的是": dict(
            img="img/fig-ggk-temperament.jpg", tag="抑郁质特点",
            a="抑郁质的人内向、情绪不稳定，典型表现是敏感、细腻、多愁善感、行为偏慢；活泼好动、精力旺盛偏多血质/胆汁质。",
            src="大学生心理健康 · 气质",
        ),
        "与记忆功能直接相关的脑结构是": dict(
            img="img/fig-ggk-brain.jpg", tag="大脑分区 · 颞叶与记忆",
            a="海马位于颞叶内侧，是把短时记忆巩固为长时记忆的关键结构，损伤后无法形成新的长时记忆（顺行性遗忘）；颞叶还负责听觉与语言理解的一部分。",
            src="大学生心理健康 · 大脑与心理",
        ),
        "气质的本质是": dict(
            img="img/fig-ggk-temperament.jpg", tag="气质 · 先天与稳定",
            a="气质是心理活动的动力特征（速度、强度、稳定性、指向性），由神经系统类型决定，先天性强、稳定性高，无好坏之分；性格则更多受后天环境影响、可塑。",
            src="大学生心理健康 · 气质与性格",
        ),
        "房树人测验属于": dict(
            img="img/fig-ggk-htp-intro.jpg", tag="房树人测验 · 投射法",
            a="房树人测验（HTP）由美国心理学家 Buck 于 1948 年提出，让受测者自由画房子、树、人，通过绘画内容投射其潜意识，属于投射测验，不是人格问卷，也不是智力或成绩测验。",
            src="大学生心理健康 · 房树人测验",
        ),
        '房树人测验中,"房子"主要对应': dict(
            img="img/fig-ggk-htp-house.jpg", tag="房树人 · 房子的含义",
            a="房子主要投射家庭关系与安全感：房屋样式、门窗、屋顶、有无烟囱等都反映家庭氛围和对亲密关系的感受。题图为不同房屋样式对应的含义表。",
            src="大学生心理健康 · 房树人测验",
        ),
        '房树人测验中,"人"主要对应': dict(
            img="img/fig-ggk-htp-person.jpg", tag="房树人 · 人的含义",
            a="人（尤其是自画像）主要投射个体的自我形象和自我评价：人物大小、位置、五官、四肢反映自我概念、情绪状态和人际态度。题图为人物画类型及用途。",
            src="大学生心理健康 · 房树人测验",
        ),
    },
    "kf": {
        "全面康复的五大模块中,处于核心地位的是": dict(
            img="img/fig-kf-modules.svg", tag="全面康复五大模块",
            a="全面康复由医学康复、教育康复、职业康复、社会康复、工程康复构成，其中医学康复是核心和基础——先解决功能问题，其余模块才谈得上；教育、职业、社会康复都要建立在医学康复的基础上。",
            src="康复医学导论 · 康复医学的基本概念",
        ),
        "ICIDH 的层级顺序是": dict(
            img="img/fig-kf-icf.svg", tag="ICIDH 与 ICF",
            a="ICIDH（1980）按疾病结局分三层：疾病/紊乱 → 损伤（impairment，结构功能异常）→ 残疾（disability，能力受限）→ 残障（handicap，社会参与受限）。ICF（2001）改为身体功能与结构、活动、参与三个维度，并补充环境和个人因素。",
            src="康复医学导论 · 残疾的医学模式",
        ),
        "ICF 相比 ICIDH 增加的两个维度是": dict(
            img="img/fig-kf-icf.svg", tag="ICF 的两个背景因素",
            a="ICF 在 ICIDH 的基础上增加环境因素和个人因素两个维度：环境因素（设施、社会支持、政策）与个人因素（年龄、性别、心理特质）共同影响功能状态，体现\"功能是人与环境互动的结果\"。",
            src="康复医学导论 · 国际功能分类",
        ),
        "康复团队的负责人是": dict(
            img="img/fig-kf-team.jpg", tag="以患者为中心的康复团队",
            a="康复团队以康复医师为负责人，由 PT、OT、ST、康复护士、假肢矫形器师、心理咨询师、社工等组成，围绕患者共同制定和调整康复计划。",
            src="康复医学导论 · 康复服务模式与团队",
        ),
        "负责大运动功能(肌力、平衡、步态)治疗的是": dict(
            img="img/fig-kf-team.jpg", tag="康复团队分工 · PT",
            a="PT 物理治疗师负责大运动功能（肌力、关节活动度、平衡、步态、转移）；OT 作业治疗师负责日常生活活动与上肢功能；ST 言语治疗师负责言语、吞咽与认知；假肢矫形器师负责辅具。",
            src="康复医学导论 · 康复服务模式与团队",
        ),
        "康复三期评定中,入院时进行的是": dict(
            img="img/fig-kf-assessment.svg", tag="康复评定的分期",
            a="康复评定按时间分三期：初期评定在入院初期完成，目的是摸清功能状况、障碍程度和康复潜力，定目标与计划；中期评定在治疗中期进行、可多次，看效果并调整；末期评定在治疗结束前进行，评价效果、给回归家庭社会的建议。",
            src="康复医学导论 · 康复诊疗流程",
        ),
        "简述全面康复的五大模块及医学康复的地位。": dict(
            img="img/fig-kf-modules.svg", tag="全面康复五大模块",
            a="五大模块：医学康复、教育康复、职业康复、社会康复、工程康复。医学康复以改善躯体功能、控制疼痛和并发症为主，是其余四者的基础与前提——功能不改善，教育、就业、社会参与都无从谈起，故处于核心地位。",
            src="康复医学导论 · 康复医学的基本概念",
        ),
        "简述 ICIDH 与 ICF 的区别(至少 3 点)。": dict(
            img="img/fig-kf-icf.svg", tag="ICIDH → ICF",
            a="①视角：ICIDH 是\"疾病结局\"模式，ICF 是\"功能与健康\"模式；②层级：ICIDH 为损伤→残疾→残障（单向），ICF 为身体功能与结构、活动、参与（相互影响）；③维度：ICF 新增环境因素与个人因素；④用途：ICF 可用于功能评估、康复目标和政策制定，适用范围更广。",
            src="康复医学导论 · 国际功能分类",
        ),
        "简述残疾的三级预防及其举例。": dict(
            img="img/fig-kf-prevention.svg", tag="残疾三级预防",
            a="一级预防（防发生）：优生优育、计划免疫、安全生产、交通安全、健康教育，如接种疫苗防小儿麻痹；二级预防（防伤残）：早发现、早诊断、早治疗、早期康复，如新生儿听力筛查、脑卒中后尽早康复；三级预防（防残障）：残疾后积极康复、功能代偿、环境改造、职业训练，防止功能进一步衰退并重返社会。",
            src="康复医学导论 · 残疾的预防",
        ),
        "简述康复病历与普通病历的区别、三期评定的时点。": dict(
            img="img/fig-kf-assessment.svg", tag="康复评定的分期",
            a="康复病历以功能障碍为中心（记录功能状况、活动能力、参与限制、康复目标与计划），普通病历以疾病诊断和治疗为中心。三期评定：初期评定在入院初期、中期评定在治疗中期（可多次）、末期评定在治疗结束前进行。",
            src="康复医学导论 · 康复诊疗流程",
        ),
    },
}


def apply_media(data):
    for sid, m in MEDIA.items():
        for g in data["quiz"].get(sid, []):
            for it in g.get("items", []):
                ov = m.get(it.get("q"))
                if ov:
                    it.update(ov)


# 解剖题现在来自学习通 5 套练习，题干与旧卡片不同：按关键词复用图库
JPX_KEY = [
    ("胸骨角", "胸骨角平对第几肋"),
    ("喉腔最狭窄", "喉的最狭窄处在"),
    ("右主支气管特点", "异物最容易进入"),
    ("阑尾", "阑尾的体表投影在"),
    ("最大的消化腺", "人体最大的消化腺是"),
    ("膀胱三角", "膀胱三角的特点是"),
    ("维持子宫前倾", "维持子宫前倾的韧带是"),
    ("肾窦", "肾门内的腔隙称为"),
    ("肋膈隐窝", "胸膜腔的最低点是"),
    ("生理弯曲", "脊柱生理弯曲中,凸向前的是"),
]


def apply_jpx_key(data):
    for kw, mk in JPX_KEY:
        cnt = 0
        for g in data["quiz"].get("jpx", []):
            for it in g.get("items", []):
                if cnt >= 2 or it.get("img"):
                    continue
                if kw in (it.get("q") or ""):
                    it.update({k: v for k, v in MEDIA["jpx"][mk].items()
                               if k in ("img", "tag", "a", "src")})
                    cnt += 1


def read(name):
    p = SRC / name
    return p.read_text(encoding="utf-8") if p.exists() else ""


# ---------- 背诵单：| 问 | 答 | ----------
def parse_recite(md):
    sections, cur = [], None
    for line in md.splitlines():
        m = re.match(r"^##\s+(.+)$", line)
        if m:
            cur = dict(name=m.group(1).strip(), cards=[])
            sections.append(cur)
            continue
        if not cur:
            continue
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2:
            continue
        q, a = cells[0], "|".join(cells[1:]).strip()
        if q in ("问", "") or re.fullmatch(r"[-: ]+", q):
            continue
        cur["cards"].append(dict(q=q, a=a))
    return [s for s in sections if s["cards"]]


# ---------- 答案区 ----------
def parse_answer_block(lines):
    text = "\n".join(lines).strip()
    # 1-5 BBDDB　6-10 BCABC
    if re.search(r"\d+\s*-\s*\d+\s+[A-Z]", text):
        ans = []
        for a, b, letters in re.findall(r"(\d+)\s*-\s*(\d+)\s+([A-Z]+)", text):
            a, b = int(a), int(b)
            letters = list(letters)
            if len(letters) == b - a + 1:
                ans.extend(letters)
            else:  # 全角空格分隔的 "1 ABC 2 ABC"
                break
        if ans:
            return dict(kind="seq", ans=ans)
    # 1 ABC　2 ABC
    multi = re.findall(r"(?:^|[　\s])(\d+)\s+([A-D]{1,4})(?=[　\s]|$)", text)
    if multi and re.search(r"[　\s]\d+\s+[A-D]", text):
        return dict(kind="multi", ans={int(n): s for n, s in multi})
    # 1 F　2 T
    judge = re.findall(r"(?:^|[　\s])(\d+)\s+([TF])(?=[　\s]|$)", text)
    if judge and re.search(r"[　\s]\d+\s+[TF]", text):
        return dict(kind="judge", ans={int(n): s for n, s in judge})
    # 1. xxx  可能一行排多个（"1. sat　2. hearing …"）
    items = {}
    t2 = re.sub(r"[　\s]+(?=\d+\.\s)", "\n", text)
    for n, body in re.findall(r"^(\d+)\.\s*(.+)$", t2, re.M):
        items[int(n)] = body.strip()
    return dict(kind="lines", ans=items)


def split_sections(md, level=2):
    """按 ## 切分，返回 [(title, [lines])]"""
    parts, title, buf = [], None, []
    for line in md.splitlines():
        m = re.match(r"^##\s+(.+)$", line) if level == 2 else re.match(r"^###\s+(.+)$", line)
        if m:
            if title is not None:
                parts.append((title, buf))
            title, buf = m.group(1).strip(), []
        elif title is not None:
            buf.append(line)
    if title is not None:
        parts.append((title, buf))
    return parts


# ---------- 题目区 ----------
def parse_choice_items(lines, letters="ABCD"):
    text = "\n".join(lines)
    blocks = re.split(r"(?m)^(?=\d+\.\s)", text)
    items = []
    for b in blocks:
        b = b.strip()
        if not b:
            continue
        m = re.match(r"(\d+)\.\s*(.+)", b, re.S)
        if not m:
            continue
        n, body = int(m.group(1)), m.group(2)
        # 找到第一个选项标记 A.
        am = re.search(r"(?<![A-Za-z])A[.、]\s*", body)
        if not am:
            continue
        q = body[: am.start()].strip()
        rest = body[am.start():]
        rest = " ".join(x.strip() for x in rest.splitlines())
        splits = list(re.finditer(r"(?<![A-Za-z])([%s])[.、]\s*" % letters, rest))
        opts = {}
        for i, sm in enumerate(splits):
            end = splits[i + 1].start() if i + 1 < len(splits) else len(rest)
            opts[sm.group(1)] = rest[sm.end():end].strip()
        if len(opts) >= 2:
            items.append(dict(n=n, q=q, opts=opts))
    return items


def parse_numbered_lines(lines):
    text = "\n".join(lines)
    items = []
    for m in re.finditer(r"(?m)^(\d+)\.\s*(.+)$", text):
        items.append(dict(n=int(m.group(1)), q=m.group(2).strip()))
    return items


def type_of(title):
    t = title
    if "多选" in t or "多项选择" in t or "多选题" in t:
        return "multi"
    if "判断" in t:
        return "judge"
    if "判断" in t:
        return "judge"
    if "填空" in t:
        return "fill"
    if "简答" in t:
        return "essay"
    if "案例" in t:
        return "case"
    if "选择" in t or "单选" in t:
        return "single"
    return "single"


def clean_title(title):
    t = re.sub(r"^[一二三四五六七八九十]+、", "", title)
    t = re.sub(r"[（(].*?[)）]\s*$", "", t).strip()
    return t or title


def parse_quiz(md, sid):
    if sid == "ggjr":
        return parse_practical(md)
    secs = split_sections(md)
    # 找答案区
    q_parts, a_parts = [], []
    in_ans = False
    for title, lines in secs:
        if "答案" in title:
            in_ans = True
            a_parts = split_sections_by_3(lines)
            continue
        if in_ans:
            continue
        q_parts.append((title, lines))
    groups = []
    for idx, (title, lines) in enumerate(q_parts):
        typ = type_of(title)
        ans = None
        if idx < len(a_parts):
            ans = parse_answer_block(a_parts[idx][1])
        g = dict(title=clean_title(title), type=typ)
        if typ in ("single", "multi"):
            items = parse_choice_items(lines, "ABCDEF" if sid == "ggjr_obj" else "ABCD")
            if ans:
                for it in items:
                    n = it["n"]
                    if ans["kind"] in ("seq", "lines"):
                        if 1 <= n <= len(ans["ans"]):
                            it["ans"] = ans["ans"][n - 1] if ans["kind"] == "seq" else ans["ans"].get(n)
                    elif ans["kind"] == "multi":
                        it["ans"] = ans["ans"].get(n)
            g["items"] = items
        elif typ == "judge":
            items = parse_numbered_lines(lines)
            amap = ans["ans"] if ans and ans["kind"] == "judge" else {}
            for it in items:
                it["ans"] = amap.get(it["n"])
            g["items"] = items
        else:
            items = parse_numbered_lines(lines)
            amap = ans["ans"] if ans and ans["kind"] == "lines" else {}
            for it in items:
                it["a"] = amap.get(it["n"], "")
            g["items"] = items
        # 统计有效题
        g["items"] = [it for it in g["items"] if it.get("ans") is not None or it.get("a")]
        groups.append(g)
    return groups


def split_sections_by_3(lines):
    parts, title, buf = [], None, []
    for line in lines:
        m = re.match(r"^###\s+(.+)$", line)
        if m:
            if title is not None:
                parts.append((title, buf))
            title, buf = m.group(1).strip(), []
        elif title is not None:
            buf.append(line)
    if title is not None:
        parts.append((title, buf))
    return parts


# ---------- 骨骼肌肉：表格卡片 ----------
def parse_practical(md):
    cards = []
    group = "骨性标志"
    for line in md.splitlines():
        m = re.match(r"^##\s+([A-C]) 组[·\s]*(.+)", line)
        if m:
            group = m.group(2).strip()
            continue
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 3:
            continue
        if cells[0] in ("#", "") or re.fullmatch(r"[-: ]+", cells[0]):
            continue
        code = cells[0]
        if not re.match(r"[ABC]\d+", code):
            continue
        if len(cells) >= 5:  # 肌肉：编号|名称|起点|止点|功能
            front = f"{code} {cells[1]}"
            back = f"<b>起点</b>：{cells[2]}<br><b>止点</b>：{cells[3]}<br><b>功能</b>：{cells[4]}"
        elif len(cells) == 3:  # 骨性标志/概念：编号|名称|要点
            front = f"{code} {cells[1]}"
            back = cells[2]
        else:
            front = f"{code} {cells[1]}"
            back = " | ".join(cells[2:])
        cards.append(dict(n=code, group=group, q=front, a=back))
    # 按组切成 groups
    groups = []
    for c in cards:
        if not groups or groups[-1]["title"] != c["group"]:
            groups.append(dict(title=c["group"], type="practical", items=[]))
        groups[-1]["items"].append(c)
    return groups


def main():
    data = dict(subjects=[], notes={}, recite={}, quiz={}, lessons={}, built_at="2026-12-01")
    for s in SUBJECTS:
        sid = s["id"]
        data["subjects"].append({k: s[k] for k in
                                 ("id", "name", "short", "color", "exam", "tip")})
        data["notes"][sid] = read(s["note"])
        lesson_file = f"讲课_{s['short']}.md"
        if (SRC / lesson_file).exists():
            data["lessons"][sid] = read(lesson_file)
        data["recite"][sid] = parse_recite(read(s["recite"]))
        try:
            data["quiz"][sid] = parse_quiz(read(s["quiz"]), sid)
        except Exception as e:
            print(f"[ERR] {sid}: {e}")
            data["quiz"][sid] = []
        if sid == "ggjr":
            extra = SRC / "题库_骨骼肌肉_客观.md"
            if extra.exists():
                data["quiz"][sid] += parse_quiz(extra.read_text(encoding="utf-8"), "ggjr_obj")
        if sid == "jpx":
            prac = pathlib.Path(__file__).parent / "jpx_practice.json"
            if prac.exists():
                extra = [g for g in data["quiz"]["jpx"]
                         if g["type"] in ("essay", "case")]
                data["quiz"]["jpx"] = json.loads(
                    prac.read_text(encoding="utf-8")) + extra
    apply_media(data)
    apply_jpx_key(data)
    OUT.write_text("window.DATA=" + json.dumps(data, ensure_ascii=False)
                   + ";\n", encoding="utf-8")
    # 后端使用的受保护资料副本（不对外静态提供）
    mat = pathlib.Path(__file__).parent / "server" / "private" / "materials.json"
    mat.parent.mkdir(parents=True, exist_ok=True)
    mat.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    # 统计
    for s in SUBJECTS:
        sid = s["id"]
        rc = sum(len(x["cards"]) for x in data["recite"][sid])
        qtot = 0
        detail = []
        for g in data["quiz"][sid]:
            qtot += len(g["items"])
            detail.append(f'{g["title"][:8]}:{len(g["items"])}')
        print(f'{s["short"]:6s} 背诵 {rc:3d}  题库 {qtot:3d}  [{", ".join(detail)}]')


if __name__ == "__main__":
    main()