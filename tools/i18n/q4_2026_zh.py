# -*- coding: utf-8 -*-
"""Simplified Chinese for copy added Oct-Dec 2026: FC/FD/FE/FP lockers, door finder,
tool-cabinet quick picks, and the generated range titles / meta descriptions (q4_rules)."""
import re

Q4 = {
# ---- titles kept as already published ----
"Steel Locker Malaysia — Staff &amp; Hostel, from RM615 | Primaxs": "马来西亚钢制置物柜 — RM615 起 | Primaxs",
"Mould Rack Malaysia — Pull-Out, Made by Tanko | Primaxs": "马来西亚模具架 — RM9,471 起 | Primaxs",
"Tool Cabinet Malaysia — Heavy Duty &amp; On Wheels, from RM1,025 | Primaxs": "马来西亚工具柜、工具箱与推车 — RM1,025 起 | Primaxs",
"Steel Perforated Board Malaysia — from RM168.70 | Primaxs": "马来西亚洞洞板与工具展示板 | Primaxs",
"Steel Locker FBB (Grey) Malaysia — from RM1,832 | Primaxs": "马来西亚钢制置物柜 FBB（灰色）— RM1,832 起 | Primaxs",
"Steel Locker FBA (White) Malaysia — from RM1,350 | Primaxs": "马来西亚钢制置物柜 FBA（白色）— RM1,350 起 | Primaxs",
"Mould Racks Malaysia — from RM9,471 | Primaxs": "马来西亚模具架型号对比 — RM9,471 起 | Primaxs",
# ---- meta descriptions ----
"Steel lockers for factory staff and worker hostels: 2 to 15 doors, ventilated, combination or key lock. See which models meet the Act 446 hostel size.": "工厂员工与外劳宿舍钢制置物柜：2 至 15 门，通风设计，密码锁或钥匙锁。查看哪些型号符合 446 法令的宿舍尺寸要求。",
"Pull-out mould racks from Tanko, the Taiwan manufacturer since 1975: 1,000kg per level, from RM9,471. Installed in Malaysia by exclusive distributor Primaxs.": "Tanko 抽拉式模具架，台湾制造商，始于 1975 年：每层承重 1,000kg，RM9,471 起。由马来西亚独家总代理 Primaxs 安装。",
"Industrial steel perforated boards and tool display boards from RM168.70, with hooks, bins and 5S shadow boards. Free delivery and installation in Selangor &amp; KL.": "工业钢制洞洞板与工具展示板，RM168.70 起，备有挂钩、料盒与 5S 影子板。雪兰莪与吉隆坡免费配送及安装。",
"Tanko FBB grey steel lockers in Malaysia: 16 models, W900 mm, 2 to 15 compartments, key or combination lock. From RM1,832.": "Tanko FBB 灰色钢制置物柜，马来西亚供应：16 款，宽 900 mm，2 至 15 格，钥匙锁或密码锁。RM1,832 起。",
"Tanko FBA white steel lockers with rubber wood top: 4 models, W900 mm, 2 or 4 compartments, key or combination lock. From RM1,350.": "Tanko FBA 白色钢制置物柜，橡胶木台面：4 款，宽 900 mm，2 或 4 格，钥匙锁或密码锁。RM1,350 起。",
"Tanko EKC tilt-out bin carts: 28 models, bins tilt 50° for picking, 4-inch castors rated 400 kg. Reference prices from RM3,133.": "Tanko EKC 斜口料盒推车：28 款，料盒可倾斜 50° 取料，4 寸脚轮承重 400 kg。参考价 RM3,133 起。",
"Tilt-Out Bin Cart EKC Malaysia — from RM3,133 | Primaxs": "马来西亚斜口料盒推车 EKC — RM3,133 起 | Primaxs",
"Tilt-Out Bin Cart EKC": "斜口料盒推车 EKC",
"Perforated board (part, sold separately)": "洞洞板（配件，另购）",
"Tray (part, sold separately)": "托盘（配件，另购）",
# ---- accessory specs (tools/add_accessory_specs.py) ----
'ABS division boxes for a 50 mm first drawer TK-8711：W74xD74xH26 mm TK-8712：W148xD74xH26 mm TK-8713：W148xD148xH26 mm Black (PP / anti-static) is optional': '第一层抽屉高 50 mm 用 ABS 分隔盒 TK-8711：W74xD74xH26 mm TK-8712：W148xD74xH26 mm TK-8713：W148xD148xH26 mm 可选黑色（PP／防静电）',
'ABS division boxes for a 75 mm first drawer TK-8721：W74xD74xH45 mm TK-8722：W148xD74xH45 mm TK-8723：W148xD148xH45 mm Black (PP / anti-static) is optional': '第一层抽屉高 75 mm 用 ABS 分隔盒 TK-8721：W74xD74xH45 mm TK-8722：W148xD74xH45 mm TK-8723：W148xD148xH45 mm 可选黑色（PP／防静电）',
'ABS division boxes for a 100 mm first drawer TK-8731：W74xD74xH70 mm TK-8732：W148xD74xH70 mm TK-8733：W148xD148xH70 mm Black (PP / anti-static) is optional': '第一层抽屉高 100 mm 用 ABS 分隔盒 TK-8731：W74xD74xH70 mm TK-8732：W148xD74xH70 mm TK-8733：W148xD148xH70 mm 可选黑色（PP／防静电）',
'Pull-out shelf RPB-92：W733xD444mm, steel, 45kg load capacity Drawer set RPB-91：W865xD425xH312mm, steel, 45kg load capacity': '抽拉层板 RPB-92：W733xD444mm，钢制，承重 45kg 抽屉组 RPB-91：W865xD425xH312mm，钢制，承重 45kg',
'Shelf EKC-P02：W630xD230xH40mm, steel, 50kg load capacity Perforated board EKC-P07：W632xD14xH455mm, steel': '层板 EKC-P02：W630xD230xH40mm，钢制，承重 50kg 洞洞板 EKC-P07：W632xD14xH455mm，钢制',
'Dimensions：W746xD646xH250mm Included per side：Universal socket 110V~220V x 2 sets, air coupling (1 hole) x 1 set Power plugs not included': '尺寸：W746xD646xH250mm 每侧内含：110V~220V 万用插座 x 2 组，气动接头（单孔）x 1 组 不含插头',
'Power tower': '电源塔',
'Outer dimensions：W168xD415xH115mm Inner dimensions：W146xD374xH95mm Material：Drawer ▸ ABS, front window ▸ PS Items included：Colored label, divider Loading：10 kg': '外部尺寸：W168xD415xH115mm 内部尺寸：W146xD374xH95mm 材质：抽屉 ▸ ABS，前窗 ▸ PS 内含：彩色标签、隔板 承重：10 kg',
'Outer dimensions：W160xD450xH117mm Inner dimensions：W120xD385xH98mm Material：PP, PS Items included：Colored label, divider Loading：10kg per drawer': '外部尺寸：W160xD450xH117mm 内部尺寸：W120xD385xH98mm 材质：PP、PS 内含：彩色标签、隔板 承重：每屉 10kg',
'Dimensions：W1000xD448xH216 mm Loading：50kg load capacity': '尺寸：W1000xD448xH216 mm 承重：50kg',
'DD-31 / DD-32 shelf': 'DD-31 / DD-32 层板',
# ---- range links, storage-system FAQs, FC FD FE FP (22 Dec) ----
'Compare and choose': '选购参考',
'Tool cabinet vs tool chest vs trolley: which to buy': '工具柜、工具箱与工具车怎么选（英文指南）',
'Tool cabinet buying guide for workshops': '车间工具柜选购指南（英文）',
'How to maintain a tool cabinet': '工具柜保养方法（英文指南）',
'How to choose a workbench': '如何选择工作台（英文指南）',
'Heavy duty workbench guide: loads and tops': '重型工作台指南：承重与台面（英文）',
'Workbench top materials compared': '工作台台面材质对比（英文指南）',
'How high should a workbench be?': '工作台多高才合适？（英文指南）',
'Stainless steel benches for food, pharma and labs': '食品、制药与实验室用不锈钢工作台（英文指南）',
'ESD and anti-static workbench guide': 'ESD 防静电工作台指南（英文）',
'ESD storage: anti-static drawers and bins': 'ESD 防静电抽屉与零件盒（英文指南）',
'CNC tool storage guide: BT, HSK and ISO': 'CNC 刀具收纳指南：BT、HSK 与 ISO（英文）',
'Modular workstations and 5S layout': '模块化工作站与 5S 布局（英文指南）',
'Hanger racks and louvre panels for bins': '挂架与百叶板零件盒收纳（英文指南）',
'Parts, bin and document storage for spares rooms': '备件室零件、物料盒与文件收纳（英文指南）',
'Steel document cabinets for production offices': '生产办公室用钢制文件柜（英文指南）',
'Shadow boards and tool control': '工具影子板与工具管理（英文指南）',
'Metal pegboard: sizes, hooks and prices': '金属洞洞板：尺寸、挂钩与价格（英文指南）',
'Pegboard display walls for shops': '店铺洞洞板展示墙（英文指南）',
'Warehouse racking, mould racks and shelving guide': '仓库货架、模具架与层架指南（英文）',
'Steel locker buying guide': '钢制置物柜选购指南（英文）',
'Industrial storage systems in Malaysia: types and prices': '马来西亚工业仓储系统：类型与价格（英文指南）',
'Heavy duty tool cabinets: sizes and prices': '重型工具柜：尺寸与价格',
'Standard tool cabinets compared': '标准工具柜对比',
'Tool trolleys compared': '工具车对比',
'Tilt out bin carts': '翻斗零件车',
'Heavy duty workbenches compared': '重型工作台对比',
'Stainless steel workbenches compared': '不锈钢工作台对比',
'Professional workbenches compared': '专业型工作台对比',
'Performance workbenches compared': '实用型工作台对比',
'Hexagonal workbenches': '六角工作台',
'Packing station workbenches': '包装工作台',
'Workbench accessories': '工作台配件',
'Professional workstations compared': '专业型工作站对比',
'Classic workstations compared': '经典型工作站对比',
'CNC tool cabinets compared': 'CNC 刀具柜对比',
'CNC tool cabinets with doors': '带门 CNC 刀具柜',
'CNC tool trolleys': 'CNC 刀具车',
'Document cabinets compared': '文件柜对比',
'Document trays': '文件盘',
'Hanger racks compared': '挂架对比',
'Display stands': '展示架',
'Parts cabinets compared': '零件柜对比',
'Parts bins compared': '零件盒对比',
'Tilt out bins and team cases': '翻斗盒与组合盒',
'Perforated boards compared': '洞洞板对比',
'Pegboard hangers': '洞洞板挂件',
'Pegboard hooks': '洞洞板挂钩',
'Mould racks compared': '模具架对比',
'Pull-out racks': '抽拉式货架',
'What storage systems does Primaxs supply in Malaysia?': 'Primaxs 在马来西亚供应哪些仓储系统？',
'Industrial storage systems made by Tanko in Taiwan: workbenches, modular workstations, tool cabinets, CNC tool storage, parts cabinets, hanger racks, mould racks, steel lockers, shoe cabinets, phone lockers and perforated boards. Delivery and installation are free in Selangor and Kuala Lumpur, and outstation delivery is charged.': '台湾 Tanko 制造的工业仓储系统：工作台、模块化工作站、工具柜、CNC 刀具收纳、零件柜、挂架、模具架、钢制置物柜、鞋柜、手机置物柜和洞洞板。雪兰莪和吉隆坡免费送货及安装，外坡送货另计。',
'What size heavy duty tool storage cabinet do I need?': '我需要多大的重型工具柜？',
'Start from the heaviest drawer. Up to 100kg per drawer, a standard EA drawer is enough; above that, choose T drawers rated 200kg. Then pick the height: H700mm fits under or beside a bench, H1000mm works as a standing surface and H1200mm gives the most drawers for the floor space. Widths are W566 or W718mm.': '先看最重的抽屉。每屉 100kg 以内，标准 EA 抽屉就够；超过则选承重 200kg 的 T 型抽屉。再选高度：H700mm 可放在工作台下方或旁边，H1000mm 台面适合站立作业，H1200mm 在同样占地下抽屉最多。宽度有 W566 和 W718mm。',
'What is the difference between a tool box cabinet and a heavy duty tool cabinet?': '工具箱柜和重型工具柜有什么区别？',
'A tool box or chest is made to be carried or rolled and holds hand tools in light drawers. A heavy duty tool cabinet stays in one place, or on 1,000kg castors as the EA-7M, and carries 100 to 200kg in each drawer behind a central lock.': '工具箱便于携带或推动，用轻型抽屉放手工具。重型工具柜固定放置（EA-7M 则配承重 1,000kg 的脚轮），每屉承重 100 至 200kg，并有中央锁。',
'Shoe Cabinet': '鞋柜',
'Tanko Steel Shoe Cabinet — Malaysia': 'Tanko 钢制鞋柜 — 马来西亚',
'The FC shoe cabinet is a modular steel door-front cabinet in one footprint, W890 x D350 mm. Twelve layouts run from two layers of three large compartments up to nine layers of 27 small ones, so a site can match compartments to headcount instead of buying a bigger frame. Doors close on a magnetic catch and hold open at 90°, every door has a colour label slot, and a tip-over restraint anchors tall units to the wall.': 'FC 鞋柜是带门的模块化钢制鞋柜，占地统一为 W890 x D350 mm。共有十二种布局，从两层 3 个大格到九层 27 个小格，可按人数选择格数，不必换更大的柜体。柜门为磁吸式，可 90° 定位敞开，每扇门都有彩色标签位，高柜配有防倾倒固定件，可锚固在墙上。',
'Typical uses: changing rooms, cleanroom gowning areas, food plants, schools, mosques and staff entrances.': '适用场所：更衣室、洁净室更衣区、食品厂、学校、清真寺和员工入口。',
'Manufactured in Taiwan by Tanko &middot; supplied and supported in Malaysia by Primaxs Marketing &middot; nationwide delivery.': '台湾 Tanko 制造 &middot; Primaxs Marketing 在马来西亚供货及售后 &middot; 全国送货。',
'Door': '柜门',
'Magnetic door catch': '磁吸门扣',
'90° hold open': '90° 定位敞开',
'Tip-over restraint': '防倾倒固定件',
'Cabinet Legs': '柜脚',
'All 48 Shoe Cabinet models': '全部 48 款鞋柜',
'Doors / layout': '门数／布局',
'Top / legs': '顶板／柜脚',
'Desktop top (G)': '顶板（G）',
'Cabinet legs (FCP-2)': '柜脚（FCP-2）',
'Desktop top + legs': '顶板 + 柜脚',
'What do the G and FCP-2 codes mean?': '型号中的 G 和 FCP-2 是什么意思？',
'A G at the end of the model number adds the desktop top panel; &#x27;+ FCP-2&#x27; adds the cabinet legs. Both can be combined, for example FCB-309G + FCP-2.': '型号末尾的 G 表示加顶板；“+ FCP-2”表示加柜脚。两者可以同时选配，例如 FCB-309G + FCP-2。',
'How many pairs of shoes fit?': '可以放多少双鞋？',
'Each small (S) compartment takes one pair of work shoes or boots; a large (L) compartment takes about two pairs or a pair of safety boots plus a helmet.': '每个小格（S）可放一双工作鞋或靴子；大格（L）约可放两双，或一双安全靴加一顶安全帽。',
'Steel Shoe Cabinet Malaysia — 3 to 27 Doors | Primaxs': '马来西亚钢制鞋柜 — 3 至 27 门 | Primaxs',
'Tanko FC steel shoe cabinets: 48 models, W890 x D350 mm, 3 to 27 doors with magnetic catch. For factories, cleanrooms, schools and surau.': 'Tanko FC 钢制鞋柜：48 款，W890 x D350 mm，3 至 27 门，磁吸门扣。适合工厂、洁净室、学校和祈祷室。',
'Tanko Key-Lock Steel Locker — Malaysia': 'Tanko 钥匙锁钢制置物柜 — 马来西亚',
'The FD locker uses the same modular steel frame as the FC shoe cabinet, W890 x D350 mm, but every door has its own key lock. Twelve layouts mix large (L) and small (S) compartments, from 3 doors to 27 doors per unit, so one series covers personal lockers for a small office and a full factory shift. Magnetic door catch, 90° hold-open, coloured labels and a hook in each compartment are standard.': 'FD 置物柜与 FC 鞋柜采用相同的模块化钢制柜体，W890 x D350 mm，但每扇门都有独立钥匙锁。十二种布局组合大格（L）和小格（S），每座 3 至 27 门，小办公室和整班工厂员工都能用同一系列。标配磁吸门扣、90° 定位敞开、彩色标签，每格内附挂钩。',
'Typical uses: factory staff lockers, hostels, schools, gyms, offices and visitor storage.': '适用场所：工厂员工置物柜、宿舍、学校、健身房、办公室和访客寄存。',
'All 48 Locker (Key Lock) models': '全部 48 款钥匙锁置物柜',
'Can one master key open every door?': '可以用一把总钥匙打开所有门吗？',
'Each door ships with its own keys. Ask us when you quote if you need master-keying or spare keys for a whole bank.': '每扇门都附有独立钥匙。如需总钥匙或整排备用钥匙，请在询价时告诉我们。',
'What is the difference between L and S compartments?': 'L 格和 S 格有什么区别？',
'L compartments are full-width doors for helmets, bags and coats; S compartments are one-third width for personal items and shoes. Layouts such as 6 (L*3+S*12) mix both in one unit.': 'L 格为大格，可放安全帽、背包和外套；S 格为小格，放个人物品和鞋子。例如 6 (L*3+S*12) 布局就在同一座柜内兼有两种。',
'Key-Lock Steel Locker Malaysia — 3 to 27 Doors | Primaxs': '马来西亚钥匙锁钢制置物柜 — 3 至 27 门 | Primaxs',
'Tanko FD key-lock steel lockers: 48 models, W890 x D350 mm, 3 to 27 doors, each with its own key. For factories, hostels and schools.': 'Tanko FD 钥匙锁钢制置物柜：48 款，W890 x D350 mm，3 至 27 门，每门独立钥匙。适合工厂、宿舍和学校。',
'Cell Phone Locker with Drawers': '抽屉式手机置物柜',
'Tanko Cell Phone Locker with Drawers — Malaysia': 'Tanko 抽屉式手机置物柜 — 马来西亚',
'The FE phone locker stores phones and small personal items in 20 or 30 individually key-locked drawers. Each drawer has a transparent front window and comes with two keys, and a drawer stop keeps it from being pulled out by accident. It can hang on a wall or stand alone, and the M versions run on 2-inch PU castors (200 kg load capacity) so it can follow the team to a briefing room. Each ABS drawer is W107 x D194 x H66 mm inside, holds up to 10 kg and takes a coloured label.': 'FE 手机置物柜有 20 或 30 个独立钥匙锁抽屉，用来存放手机和小件个人物品。每个抽屉有透明前窗，附两把钥匙，并有防脱落止挡。可挂墙或独立放置；M 款配 2 寸 PU 脚轮（承重 200 kg），可推到会议室使用。ABS 抽屉内部尺寸 W107 x D194 x H66 mm，承重 10 kg，可贴彩色标签。',
'Typical uses: phone-free production lines, cleanrooms, exam halls, secure R&amp;D areas and meeting rooms.': '适用场所：禁用手机的生产线、洁净室、考场、保密研发区和会议室。',
'Hanging design': '可挂墙设计',
'Outer Dimensions：W122xD240xH73mm Inner Dimensions：W107xD194xH66mm Material：Drawer ▸ ABS Front window ▸ PS Items Included：Colored label Loading：10 kg': '外部尺寸：W122xD240xH73mm 内部尺寸：W107xD194xH66mm 材质：抽屉 ▸ ABS，前窗 ▸ PS 内含：彩色标签 承重：10 kg',
'All 4 Cell Phone Locker with Drawers models': '全部 4 款抽屉式手机置物柜',
'How many phones does the FE locker hold?': 'FE 手机置物柜可放多少部手机？',
'One phone per drawer: 20 drawers on FEA-420 / FEA-420M and 30 drawers on FEA-630 / FEA-630M. Each drawer comes with 2 keys.': '每个抽屉放一部：FEA-420 / FEA-420M 有 20 个抽屉，FEA-630 / FEA-630M 有 30 个抽屉。每个抽屉附 2 把钥匙。',
'Can it be moved between rooms?': '可以在不同房间之间移动吗？',
'Yes. The M versions (FEA-420M, FEA-630M) sit on 2-inch PU castors with a 200 kg load capacity.': '可以。M 款（FEA-420M、FEA-630M）配 2 寸 PU 脚轮，承重 200 kg。',
'Phone Locker Malaysia — 20 or 30 Locking Drawers | Primaxs': '马来西亚手机置物柜 — 20 或 30 个带锁抽屉 | Primaxs',
'Tanko FE phone lockers: 20 or 30 key-locked drawers with see-through fronts, wall-hung or on castors. For production floors, cleanrooms and exam halls.': 'Tanko FE 手机置物柜：20 或 30 个带锁透明窗抽屉，可挂墙或配脚轮。适合生产车间、洁净室和考场。',
'Bench': '长凳',
'Tanko Steel Changing-Room Bench — Malaysia': 'Tanko 更衣室钢制长凳 — 马来西亚',
'The FP bench is a steel changing-room bench in W1000 or W1500 x D380 x H430 mm, rated for 300 kg. Benches link end-to-end for a continuous row in front of a locker bank, and leveller screws take out uneven floors.': 'FP 是更衣室钢制长凳，W1000 或 W1500 x D380 x H430 mm，承重 300 kg。多张可首尾相连，在置物柜前排成一整排；调平脚可适应不平的地面。',
'Typical uses: locker rooms, gowning areas, gyms and staff rest areas.': '适用场所：更衣室、洁净更衣区、健身房和员工休息区。',
'In a changing room': '更衣室实景',
'All 2 Bench models': '全部 2 款长凳',
'Can benches be joined?': '长凳可以连接吗？',
'Yes, FP benches are linkable so a row can run the full length of a locker bank.': '可以，FP 长凳可相互连接，排满整排置物柜的长度。',
'What load does the bench take?': '长凳承重多少？',
'300 kg on both the 1000 mm and 1500 mm versions.': '1000 mm 和 1500 mm 两款均为 300 kg。',
'Steel Changing Room Bench Malaysia — Tanko FP | Primaxs': '马来西亚更衣室钢制长凳 — Tanko FP | Primaxs',
'Tanko FP steel changing-room bench, W1000 or W1500 x D380 x H430 mm, 300 kg, linkable, with levellers. For locker rooms and gowning areas.': 'Tanko FP 更衣室钢制长凳，W1000 或 W1500 x D380 x H430 mm，承重 300 kg，可连接，带调平脚。适合更衣室和洁净更衣区。',
'3 doors, 2 layers (3 large)': '3 门，2 层（3 大格）',
'6 doors, 2 layers (6 small)': '6 门，2 层（6 小格）',
'6 doors, 3 layers (3 large + 3 small)': '6 门，3 层（3 大格 + 3 小格）',
'9 doors, 3 layers (9 small)': '9 门，3 层（9 小格）',
'9 doors, 6 layers (9 large)': '9 门，6 层（9 大格）',
'12 doors, 4 layers (12 small)': '12 门，4 层（12 小格）',
'12 doors, 6 layers (6 large + 6 small)': '12 门，6 层（6 大格 + 6 小格）',
'15 doors, 5 layers (15 small)': '15 门，5 层（15 小格）',
'15 doors, 6 layers (3 large + 12 small)': '15 门，6 层（3 大格 + 12 小格）',
'18 doors, 6 layers (18 small)': '18 门，6 层（18 小格）',
'24 doors, 8 layers (24 small)': '24 门，8 层（24 小格）',
'27 doors, 9 layers (27 small)': '27 门，9 层（27 小格）',
# ---- locker hub ----
"Key-Lock Locker (FD)": "钥匙锁置物柜（FD）", "KEY-LOCK LOCKER (FD)": "钥匙锁置物柜（FD）",
"Shoe Cabinet (FC)": "钢制鞋柜（FC）", "SHOE CABINET (FC)": "钢制鞋柜（FC）",
"Phone Locker with Drawers (FE)": "手机置物柜（FE）", "PHONE LOCKER WITH DRAWERS (FE)": "手机置物柜（FE）",
"Changing-Room Bench (FP)": "更衣室长凳（FP）", "CHANGING-ROOM BENCH (FP)": "更衣室长凳（FP）",
"122 models across 6 lines. Guide prices in Ringgit for the base configuration of each line; drawers, panels and lighting are quoted on top. Free delivery and installation in Selangor and Kuala Lumpur.": "共 6 个系列、122 个型号。表中为每个系列基本配置的马币参考价；抽屉、面板与照明另行报价。雪兰莪与吉隆坡免费配送及安装。",
"2&quot; PU castors, 2&quot; PU castors; 10 kg": "2 寸 PU 脚轮；10 kg",
"New: modular shoe cabinets and key-lock lockers (FC / FD)": "新品：模块化鞋柜与钥匙锁置物柜（FC / FD）",
"Tanko's FC and FD series share one steel frame,": "Tanko FC 与 FD 系列共用同一钢制柜体，",
", in twelve door layouts. FC doors close on a magnetic catch (shoe cabinet); FD doors each have their own key lock (personal locker). Large (L) doors are full width for helmets, bags and coats; small (S) doors are one third of the width for shoes and personal items. Add a desktop top (model suffix": "，共十二种柜门排列。FC 柜门为磁吸闭合（鞋柜）；FD 每扇门各有独立钥匙锁（个人置物柜）。大门（L）为整宽，可放安全帽、背包与外套；小门（S）为三分之一宽，适合鞋子与个人物品。任何排列均可加装台面（型号后缀",
", +18 mm) and/or cabinet legs (": "，高度 +18 mm）及／或柜脚（",
") to any layout.": "）。",
"Layers": "层数", "Doors": "门数", "Mix (L = large, S = small)": "组合（L = 大门，S = 小门）",
"Height (no top / legs)": "高度（不含台面／柜脚）", "Shoe cabinet FC": "鞋柜 FC", "Key-lock locker FD": "钥匙锁置物柜 FD",
"How to size it: count one door per person per shift. A 60-person shift on FD lockers is two 27-door units (FDD-30918) plus one 6-door unit, or four 15-door units (FDC-30312) if staff also need a large door for helmets.": "如何估算数量：每班每人一扇门。60 人一班使用 FD 置物柜，需两组 27 门（FDD-30918）加一组 6 门；若员工还需要放安全帽的大门，则用四组 15 门（FDC-30312）。",
"Also new: the": "另有新品：", "FE cell phone locker": "FE 手机置物柜",
"(20 or 30 key-locked drawers with see-through fronts, wall-hung or mobile) for phone-free production floors and cleanrooms, and the": "（20 或 30 个带钥匙锁的透明前板抽屉，可壁挂或移动），适用于禁带手机的生产车间与无尘室；以及",
"FP steel bench": "FP 钢制长凳",
"(W1000 / W1500 mm, 300 kg, linkable) for the front of a locker row.": "（W1000 / W1500 mm，承重 300 kg，可连接），适合摆放在置物柜前。",
"Steel locker by number of doors": "按门数选择钢制置物柜",
"Pick the door count first, then the style. Full-height FBA / FBB lockers suit staff who hang clothes and keep bags; the modular FD series (W890 x D350 mm, a key on every door) fits more people per metre of wall. Prices are reference prices for the lowest-cost model in each row.": "先定门数，再选款式。FBA / FBB 全高置物柜适合需要挂衣服、放背包的员工；模块化 FD 系列（W890 x D350 mm，每门一把钥匙）在同样的墙面长度内可容纳更多人。价格为每行最低价型号的参考价。",
"Full-height steel locker (FBA / FBB)": "全高钢制置物柜（FBA / FBB）", "Modular key-lock locker (FD)": "模块化钥匙锁置物柜（FD）", "From": "起价",
"2-door lockers (FBA-202W, FBB-202) meet the hostel rule of a lockable 0.35 x 0.35 x 0.9 m space per worker. For shoes only, see": "2 门置物柜（FBA-202W、FBB-202）符合宿舍规定：每名工人需有 0.35 x 0.35 x 0.9 m 的可上锁空间。只放鞋子，请看",
"FC shoe cabinets": "FC 鞋柜", "; for phones,": "；放手机，请看", "FE phone lockers": "FE 手机置物柜",
"Every locker model: compartment size, hostel rule and price": "全部置物柜型号：格内尺寸、宿舍规定与价格",
"If your lockers are for a": "如果置物柜用于", "worker hostel": "外劳宿舍",
", size matters before price. Since 1 September 2020 the Employees&rsquo; Minimum Standards of Housing, Accommodations and Amenities (Accommodation and Centralised Accommodation) Regulations 2020, made under Act 446, require each worker in employer-provided accommodation to have their own locked cupboard of at least": "，应先看尺寸再看价格。自 2020 年 9 月 1 日起，依据 446 法令制定的《2020 年雇员住房、住宿及设施最低标准（住宿及集中住宿）条例》规定，雇主提供的住宿中，每名工人须有独立的上锁储物柜，尺寸至少为",
"0.35 m &times; 0.35 m &times; 0.9 m": "0.35 m &times; 0.35 m &times; 0.9 m",
"for valuables, passport included (": "，用于存放护照等贵重物品（", "Skrine summary": "Skrine 律师楼摘要",
"). JTK certifies the accommodation, not the furniture, so a &ldquo;JTK-approved locker&rdquo; in a listing only means its compartment is big enough. Check the inside dimensions yourself.": "）。JTK 认证的是住宿，而不是家具，因此广告中的“JTK 认可置物柜”只表示格内空间足够大。请自行核对内部尺寸。",
"Bank size (mm)": "整组尺寸（mm）", "Each compartment, inside (mm)": "每格内部尺寸（mm）", "Meets hostel minimum?": "符合宿舍最低要求？",
"Price, combination lock": "价格（密码锁）", "Per door": "每门价格",
"Prices are for the combination-lock version, as published on each model page. The key-lock version carries an A suffix (for example FBB-202A), costs less and has its own page: RM1,349.60 for the FBA-202AW up to RM2,470.25 for the FBB-309A. Free delivery and installation in Selangor and Kuala Lumpur.": "价格为密码锁版本，与各型号页面一致。钥匙锁版本型号带后缀 A（例如 FBB-202A），价格较低并有独立页面：由 FBA-202AW 的 RM1,349.60 至 FBB-309A 的 RM2,470.25。雪兰莪与吉隆坡免费配送及安装。",
"What the table tells you": "如何解读此表", "Hostels:": "宿舍：",
"only the two-door models, FBA-202W and FBB-202, give every worker a compartment that meets the 0.35 &times; 0.35 &times; 0.9 m minimum. The three-column models are 272 mm wide inside, and the four- and eight-door models are too short.": "只有两门型号 FBA-202W 与 FBB-202 能让每名工人的储物格达到 0.35 &times; 0.35 &times; 0.9 m 的最低要求。三列型号内宽只有 272 mm，四门与八门型号则高度不足。",
"Factory changing rooms and line entry:": "工厂更衣室与产线入口：",
"the hostel rule does not apply there, so choose by what people store. Overalls and boots need full height (FBB-202 or FBB-303). Phones, wallets and keys fit the 8- to 15-door banks, which cost RM261.89 to RM382.92 per door with combination locks, or RM154.24 to RM274.47 with key locks.": "宿舍规定不适用于此，按存放物品选择即可。工作服与靴子需要全高柜格（FBB-202 或 FBB-303）。手机、钱包与钥匙适合 8 至 15 门的柜组，密码锁版每门 RM261.89 至 RM382.92，钥匙锁版每门 RM154.24 至 RM274.47。",
"Space:": "空间：",
"every grey bank takes the same 900 mm of wall and 515 mm of depth. In that same space an FBB-202 serves 2 people and an FBB-315 serves 15.": "每组灰色置物柜都占用 900 mm 墙面与 515 mm 深度。同样的空间，FBB-202 供 2 人使用，FBB-315 可供 15 人使用。",
"Why Tanko costs more than a typical office locker": "为什么 Tanko 比一般办公置物柜贵",
"Local office-furniture lockers on Google Shopping in October 2026 run from about RM200 to RM900 a unit. The full-height Tanko FBB lockers run RM154.24 to RM1,060.40 per door, depending on the door count and lock type. The difference buys square-hole inner panels that take every Tanko hanger, through-ventilation on each door, combination locks that come with master keys, and levelling screws so the base stays off a washed floor. If the lockers are for a short-term hostel with a tight budget, a local locker that meets the size rule is a reasonable choice. Tanko earns its price on a factory floor where the bank has to last ten years.": "2026 年 10 月 Google Shopping 上的本地办公置物柜每组约 RM200 至 RM900。Tanko FBB 全高置物柜按门数与锁型，每门 RM154.24 至 RM1,060.40。差价换来的是：可装所有 Tanko 挂件的方孔内板、每扇门的通风设计、附主钥匙的密码锁，以及让柜底离开湿地面的调整脚。若是预算有限的短期宿舍，符合尺寸规定的本地置物柜是合理选择；在需要使用十年的工厂环境，Tanko 才物有所值。",
"Real photos": "实物照片",
"A Tanko 9-door steel locker with combination locks and name-card holders.": "Tanko 9 门钢制置物柜，配密码锁与名牌插槽。",
"What sizes do Tanko FC and FD lockers come in?": "Tanko FC 与 FD 置物柜有哪些尺寸？",
"All twelve layouts are W890 x D350 mm. Height runs from 412 mm (3 large or 6 small doors) to 1612 mm (27 small doors); a desktop top adds 18 mm and FCP-2 legs raise the unit off the floor.": "十二种排列均为 W890 x D350 mm。高度由 412 mm（3 大门或 6 小门）至 1612 mm（27 小门）；加装台面增高 18 mm，FCP-2 柜脚可将柜体抬离地面。",
"What is the difference between the FC shoe cabinet and the FD locker?": "FC 鞋柜与 FD 置物柜有什么分别？",
"Same frame and layouts. FC doors close on a magnetic catch with no lock, for shoes at a clean-area entrance; FD doors each have a key lock, for personal belongings.": "柜体与排列相同。FC 柜门为磁吸闭合、不带锁，适合洁净区入口放鞋；FD 每扇门都有钥匙锁，适合存放个人物品。",
"Is there a locker for mobile phones?": "有放手机的置物柜吗？",
"Yes. The Tanko FE cell phone locker has 20 or 30 key-locked drawers with transparent fronts and 2 keys per drawer, wall-hung or on castors (FEA-420M / FEA-630M).": "有。Tanko FE 手机置物柜有 20 或 30 个带钥匙锁的透明前板抽屉，每屉 2 把钥匙，可壁挂或带脚轮（FEA-420M / FEA-630M）。",
"Which steel lockers meet the Act 446 hostel requirement?": "哪些钢制置物柜符合 446 法令的宿舍要求？",
"The 2020 accommodation regulations under Act 446 require a locked cupboard of at least 0.35 m by 0.35 m by 0.9 m for each worker in employer-provided accommodation. Of the Tanko range, the two-door models FBA-202W and FBB-202 meet it. Multi-tier lockers with short or narrow compartments do not, whatever the listing says.": "446 法令下的 2020 年住宿条例规定，雇主提供的住宿中，每名工人须有至少 0.35 m x 0.35 m x 0.9 m 的上锁储物柜。Tanko 系列中，两门型号 FBA-202W 与 FBB-202 符合要求。格子太矮或太窄的多层置物柜并不符合，无论广告怎么写。",
"How much does a steel locker cost in Malaysia?": "马来西亚的钢制置物柜多少钱？",
"Local office-furniture lockers listed on Google Shopping in October 2026 run from about RM200 to RM900 a unit. Tanko key-lock lockers start at RM614.55 for the three-door FDA-303 and RM1,349.60 for the two-door FBA-202AW, and the range goes to RM3,928.30 for the 15-door FBB-315. The full-height FBB lockers work out at RM154.24 to RM1,060.40 per door, with free delivery and installation in Selangor and Kuala Lumpur.": "2026 年 10 月 Google Shopping 上的本地办公置物柜每组约 RM200 至 RM900。Tanko 钥匙锁置物柜由三门 FDA-303 的 RM614.55 及两门 FBA-202AW 的 RM1,349.60 起，最高为 15 门 FBB-315 的 RM3,928.30。FBB 全高置物柜折合每门 RM154.24 至 RM1,060.40，雪兰莪与吉隆坡免费配送及安装。",
"Is an almari besi the same as a steel locker?": "Almari besi 就是钢制置物柜吗？",
"Mostly, yes. Almari besi, loker besi and locker besi are what Malaysian buyers call a steel locker or steel cupboard. If you mean a steel filing cupboard for documents rather than a personal locker, see the document cabinet range instead.": "大致上是。Almari besi、loker besi 与 locker besi 是马来西亚买家对钢制置物柜或铁柜的叫法。如果您要的是存放文件的铁柜而非个人置物柜，请看文件柜系列。",
"How many workers can one locker bank serve?": "一组置物柜可供多少人使用？",
"One 900 mm grey Tanko bank serves 2 to 15 people depending on the model. Two-door banks suit hostels and full uniform storage; 8- to 15-door banks suit phones, wallets and keys at a line entry or cleanroom gowning point.": "一组 900 mm 的 Tanko 灰色置物柜，视型号可供 2 至 15 人使用。两门柜适合宿舍与整套制服；8 至 15 门柜适合在产线入口或无尘室更衣处存放手机、钱包与钥匙。",
"Buying guides": "选购指南",
"Steel Shoe Cabinets for Factories, Cleanrooms &amp; Surau in Malaysia": "马来西亚工厂、无尘室与祈祷室钢制鞋柜",
"Phone Lockers for Factories, Cleanrooms &amp; Exam Halls in Malaysia": "马来西亚工厂、无尘室与考场手机置物柜",
# ---- tool cabinet hub ----
"Tool Cabinets Malaysia — Heavy Duty, On Wheels &amp; Trolleys": "马来西亚工具柜 — 重型、移动式与推车",
"Which tool cabinet? Heavy duty, on wheels or a trolley": "选哪种工具柜？重型、移动式还是推车",
"Heavy duty tool cabinets (fixed)": "重型工具柜（固定式）",
"Fixed drawer cabinets in H700, H1000 and H1200 heights for workshops and maintenance stores.": "H700、H1000 与 H1200 三种高度的固定式抽屉柜，适合车间与维修仓库。",
"Tool cabinets on wheels": "移动式工具柜", "Mobile roller cabinets that go to the job.": "可推到工位使用的移动工具柜。",
"Tool trolleys and carts": "工具推车与料盒推车",
"Open trolleys and tilt-out bin carts for line-side tools and parts.": "开放式推车与斜口料盒推车，用于产线旁的工具与零件。",
"Not sure between a tool chest, a roller cabinet and a trolley? Read": "不确定该选工具箱、移动工具柜还是推车？请阅读",
"tool trolley vs tool chest vs tool cabinet": "工具推车、工具箱与工具柜对比",
"A Tanko tool trolley with a divided drawer, beside a parts cabinet with dozens of small drawers.": "Tanko 工具推车（带分隔抽屉），旁边是有数十个小抽屉的零件柜。",
"Tool Trolley vs Tool Chest vs Tool Cabinet": "工具推车、工具箱与工具柜对比",
"Which format your workshop needs, with drawer loads, mobility, locks and Ringgit prices compared side by side.": "您的车间需要哪一种？抽屉承重、移动性、锁具与马币价格逐项对比。",
# ---- heavy duty tool cabinet ----
"Heavy duty tool cabinet sizes and prices": "重型工具柜尺寸与价格",
"Guide prices in Ringgit for the base configuration of each line; drawer layouts and division boxes are quoted on top. Free delivery and installation in Selangor and Kuala Lumpur.": "表中为每个系列基本配置的马币参考价；抽屉排列与分隔盒另行报价。雪兰莪与吉隆坡免费配送及安装。",
"Drawer rating": "抽屉承重", "100kg; T drawer 200kg": "100kg；T 抽屉 200kg", "Leveller screws": "调整脚", "W566 x D640, mobile": "W566 x D640，移动式",
"100kg, 90% extension": "100kg，90% 拉出", '4" x 2" PU castors, 1,000kg': "4 寸 x 2 寸 PU 脚轮，1,000kg",
"Not sure you need heavy duty? Compare drawer ratings across every Tanko line in the": "不确定是否需要重型？请参考各 Tanko 系列抽屉承重对比：",
"tool cabinet vs tool chest vs tool trolley guide": "工具柜、工具箱与工具推车对比指南",
"Frequently asked questions — Heavy Duty Tool Cabinets": "常见问题 — 重型工具柜",
"What makes a tool cabinet heavy duty?": "怎样才算重型工具柜？",
"The drawer slide. Tanko heavy-duty EA cabinets have standard drawers rated 100kg at 90% extension and T drawers rated 200kg at full extension, against 45 to 50kg on the standard EGA, EGM, EGL and ELA lines. The frame and central lock are built around those loads.": "关键在抽屉滑轨。Tanko EA 重型工具柜标准抽屉在 90% 拉出时承重 100kg，T 抽屉全拉出时承重 200kg；标准型 EGA、EGM、EGL 与 ELA 系列则为 45 至 50kg。柜体与中央锁也按此承重设计。",
"How much does a heavy duty tool cabinet cost in Malaysia?": "马来西亚的重型工具柜多少钱？",
"Tanko guide prices start from RM2,651.00 for the EA-7 (H700mm), RM3,313.75 for the EA-10 (H1000mm), RM3,482.45 for the EA-12 (H1200mm) and RM3,627.05 for the mobile EA-7M, in the base configuration. Delivery and installation are free in Selangor and Kuala Lumpur.": "Tanko 基本配置参考价：EA-7（H700mm）RM2,651.00 起，EA-10（H1000mm）RM3,313.75 起，EA-12（H1200mm）RM3,482.45 起，移动式 EA-7M RM3,627.05 起。雪兰莪与吉隆坡免费配送及安装。",
"Can I choose the drawer layout?": "可以选择抽屉排列吗？",
"Yes. Each EA line comes in 32 to 48 drawer-height combinations. The first drawer takes division boxes at 50 to 100mm high, 3 x 3 dividers at 150mm or 2 x 2 dividers at 200mm. Tell us what you store and we will suggest a layout.": "可以。每个 EA 系列有 32 至 48 种抽屉高度组合。第一层抽屉高 50 至 100mm 时可配分隔盒，150mm 配 3 x 3 隔板，200mm 配 2 x 2 隔板。告诉我们您要存放什么，我们会建议合适的排列。",
"Is there a mobile heavy duty tool cabinet?": "有移动式重型工具柜吗？",
"Yes. The EA-7M is the 700mm-high frame on 4 x 2 inch PU castors rated 1,000kg, with 100kg drawers at 90% extension and a central lock, from RM3,627.05.": "有。EA-7M 为 700mm 高柜体，配承重 1,000kg 的 4 x 2 寸 PU 脚轮，抽屉 90% 拉出承重 100kg，附中央锁，RM3,627.05 起。",
# ---- perforated board / rack hubs ----
"Pegboard Display Walls for Shops &amp; Showrooms": "店铺与展厅洞洞板展示墙",
"Steel pegboard walls and free-standing partitions on support poles, custom sizes up to 8 x 4 ft, with a real showroom installation.": "钢制洞洞板墙面与立柱式独立隔屏，可定制至 8 x 4 英尺，附真实展厅安装案例。",
"Metal Pegboard Malaysia": "马来西亚金属洞洞板",
"Steel vs wood vs plastic pegboard, nine board sizes with Ringgit prices, and which hooks hold what.": "钢、木、塑料洞洞板对比，九种板材尺寸与马币价格，以及各种挂钩适合挂什么。",
"A Tanko mould rack with its overhead lifting arm (rated 500kg) and pull-out levels.": "Tanko 模具架，配顶部吊臂（承重 500kg）与抽拉式层位。",
"Is a mold rack the same as a mould rack?": "Mold rack 与 mould rack 是一样的吗？",
"Yes. \"Mold rack\" is the American spelling and \"mould rack\" the British one used in Malaysia; both mean a heavy steel rack for injection molds and die sets. Tanko mold racks come in two- and three-column frames: the MB-2 from RM9,471.30 and the MB-3 from RM13,857.50, with pull-out levels rated to 1,000kg on the MB-3 and an optional overhead lifting arm rated 500kg. Free delivery and installation in Selangor and Kuala Lumpur.": "一样。“Mold rack”是美式拼写，“mould rack”是马来西亚采用的英式拼写，都是指存放注塑模与冲压模的重型钢架。Tanko 模具架有两柱与三柱两种：MB-2 为 RM9,471.30 起，MB-3 为 RM13,857.50 起；MB-3 抽拉层承重达 1,000kg，可选配承重 500kg 的顶部吊臂。雪兰莪与吉隆坡免费配送及安装。",
# ---- homepage, Dec 2026 design ----
"Phone lockers: sizes and price per phone": "手机柜：尺寸与每部手机的价格",
"Browse the range": "浏览全系产品",
"Workstations": "工作站",
"Industrial Storage &amp; Tool Cabinets — Malaysia": "工业储存与工具柜 — 马来西亚",
"New from Tanko": "Tanko 新品",
"The latest Tanko ranges, now available in Malaysia through Primaxs &mdash; ask for a Ringgit quotation.": "Tanko 最新系列，现已由 Primaxs 在马来西亚供应，欢迎索取马币报价。",
"Key-lock lockers (FD)": "钥匙锁置物柜（FD）",
"12 layouts, 3 to 27 doors": "12 种格局，3 至 27 门",
"Steel shoe cabinets (FC)": "钢制鞋柜（FC）",
"For factories, cleanrooms & surau": "适用于工厂、无尘室与祈祷室",
"Phone lockers (FE)": "手机柜（FE）",
"20 or 30 key-locked drawers": "20 或 30 个钥匙锁抽屉",
"Monitor stand WP-9031": "屏幕架 WP-9031",
"Steel, with document holder & tray": "钢制，附文件夹与托盘",
"Buying guides:": "选购指南：",
"Steel shoe cabinets": "钢制鞋柜",
"&middot;": "·",
"Phone lockers": "手机柜",
"ESD guide": "防静电指南",
"Stainless guide": "不锈钢指南",
"More about Primaxs": "更多关于 Primaxs",
"Where can I buy industrial workbenches, tool cabinets and steel lockers in Malaysia?": "在马来西亚哪里可以买到工业工作桌、工具柜和钢制置物柜？",
"(online sales), call +60 12-616 3088 (sales) or +60 3-4296 4737 (office), or": "（网上销售），致电 +60 12-616 3088（销售）或 +60 3-4296 4737（办公室），或",
"send a quote request": "提交报价请求",
"Do you deliver to Penang, Johor, East Malaysia and Singapore?": "你们送货到槟城、柔佛、东马和新加坡吗？",
"Which companies buy from Primaxs?": "哪些公司向 Primaxs 采购？",
"new factory fit-out checklist": "新厂配置清单",
"and the": "以及",
"showroom pegboard installation": "展厅洞洞板安装案例",
"From Primaxs Marketing (M) Sdn Bhd, the exclusive Malaysia distributor of Tanko industrial storage since 2006. About 1,600 Tanko models are listed on this site with dimensions and Ringgit guide prices: workbenches, tool cabinets and trolleys, steel lockers, perforated boards, CNC tool storage, parts cabinets, mould racks and modular workstations. Stock is held at our Balakong office in Seri Kembangan, Selangor. WhatsApp": "向 Primaxs Marketing (M) Sdn Bhd 采购，本公司自 2006 年起为 Tanko 工业储存产品的马来西亚独家经销商。本站列出约 1,600 款 Tanko 型号，附尺寸与马币参考价：工作桌、工具柜与推车、钢制置物柜、洞洞板、CNC 刀具存放、零件柜、模具架与模组式工作站。现货存放于雪兰莪 Seri Kembangan 的 Balakong 办公室。WhatsApp",
"Yes. Primaxs delivers across Malaysia, including Penang, Kedah, Perak, Johor, Melaka, Pahang, Sabah and Sarawak, and to Singapore. Delivery and installation are free in Selangor and Kuala Lumpur; outstation delivery is quoted separately and itemised on the quotation.": "会。Primaxs 送货至马来西亚各地，包括槟城、吉打、霹雳、柔佛、马六甲、彭亨、沙巴与砂拉越，也送往新加坡。雪兰莪与吉隆坡免费送货与安装；外州运费另行报价，并在报价单上单独列明。",
"Primaxs supplies Tanko storage to Samsung&#39;s Malaysian plant, and to factories, maintenance workshops, laboratories, training centres, warehouses and retail showrooms across Malaysia, from single benches to full-plant fit-outs. See the": "Primaxs 为三星（Samsung）马来西亚工厂供应 Tanko 储存设备，也服务全马的工厂、维修车间、实验室、培训中心、仓库与零售展厅，从单张工作桌到整厂配置。参阅",
}

# names that only occur in generated titles / descriptions
NAMES = {
"cnc tool cabinets": "CNC 刀具柜", "cnc tool cabinets with doors": "带门 CNC 刀具柜", "cnc trolley cnc tool storage": "CNC 刀具推车",
"document cabinets": "文件柜", "document trays": "文件盘", "documents tray": "文件盘", "chest of drawers household items": "抽屉柜",
"hangers perforated boards": "洞洞板挂架", "hooks perforated boards": "洞洞板挂钩",
"perforated board &amp; 5s shadow boards, malaysia": "洞洞板与 5S 影子板", "mould racks": "模具架", "pull-out racks": "抽拉式货架",
"standard tool cabinets": "标准型工具柜", "tilt out bins cart tool cabinets": "斜口料盒推车", "trolley tool cabinets": "工具推车",
"heavy duty tool cabinets": "重型工具柜", "shelf perforated board": "洞洞板层板", "monitor arm perforated board": "洞洞板显示器支架",
"display stand hanger rack": "展示架", "drill holder": "钻头架", "screwdriver holder": "螺丝刀架", "bin hanger": "料盒挂架",
"clip holder": "夹具架", "t handle holder": "T 型扳手架", "bottle holder": "瓶架", "wrench holder": "扳手架", "tray": "托盘",
"metal hook": "金属挂钩", "plastic hook": "塑料挂钩", "stainless steel hook": "不锈钢挂钩", "hanging bin": "挂式料盒", "hanging bin set": "挂式料盒组",
"mould rack (2 columns)": "模具架（两柱）", "mould rack (3 columns)": "模具架（三柱）", "packing cart": "包装推车", "packing station": "包装工作台",
"pull-out rack": "抽拉式货架", "chest of drawers": "抽屉柜", "louvred board": "百叶板", "perforated board": "洞洞板",
"stainless steel perforated board": "不锈钢洞洞板", "hanger rack": "挂板架", "parts cabinet": "零件柜", "trolley": "推车",
"tool cabinet": "工具柜", "mobile tool cabinet": "移动工具柜", "cnc tool cabinet": "CNC 刀具柜", "mobile cnc tool cabinet": "移动 CNC 刀具柜",
"cnc trolley": "CNC 刀具推车", "cnc tool cabinet with door": "带门 CNC 刀具柜", "benchwork": "钳工台",
"heavy duty workbench": "重型工作桌", "professional workbench": "专业工作桌", "performance workbench": "效能工作桌",
"steel top workbench": "钢面工作桌", "professional workstation": "专业工作站", "classic workstation": "经典工作站",
"documents cabinet (desktop)": "文件柜（桌上型）", "documents cabinet (floor-standing)": "文件柜（落地型）", "documents cabinet (with doors)": "文件柜（带门）",
}


def _name(s):
    m = re.match(r'^(.+?)(?: - (H\d+))?(?: ([A-Z]{1,5}[\d_-]?[A-Z0-9_-]*))?$', s)
    base, h, code = m.groups()
    zh = NAMES.get(base.strip().lower())
    return None if zh is None else zh + (' ' + h if h else '') + (' ' + code if code else '')


def q4_rules(s):
    m = re.match(r'^&mdash; (\d+) models?, from (RM[\d,.]+)$', s)
    if m:
        return '&mdash; %s 款，%s 起' % m.groups()
    m = re.match(r'^(\d+) layers, (\d+) compartments \((\d+) (large|small)(?: \+ (\d+) (small))?\)$', s)
    if m:
        z = {'large': '大', 'small': '小'}
        return '%s 层 %s 格（%s %s%s）' % (m[1], m[2], m[3], z[m[4]], ' + %s 小' % m[5] if m[5] else '')
    m = re.match(r'^No &mdash; (\d+) mm (high|wide)$', s)
    if m:
        return '否 &mdash; %s仅 %s mm' % ('内高' if m[2] == 'high' else '内宽', m[1])
    if re.match(r'^\d+ &times; \d+ &times; \d+$', s):
        return s
    # titles
    m = re.match(r'^(.+?)(?: Malaysia)? — (?:from (RM[\d,.]+)|(\d+) models?) \| Primaxs$', s) or re.match(r'^(.+?) Malaysia()() \| Primaxs$', s)
    if m:
        n = _name(m[1])
        if n:
            return '马来西亚%s%s | Primaxs' % (n, ' — %s 起' % m[2] if m[2] else ' — %s 款' % m[3] if m[3] else '')
    # meta descriptions
    m = re.match(r'^Tanko (.+?) in Malaysia: (\d+) (models?|model lines)(, [^.]*?(?:\.\d+)?[^.]*?)?\. ?(.*)$', s)
    if not m:
        return None
    n = _name(m[1])
    if not n:
        return None
    lines = m[3] == 'model lines'
    out = 'Tanko %s，马来西亚供应：%s %s' % (n, m[2], '个系列' if lines else '款')
    spec = m[4] or ''
    if lines:
        out += '，尺寸与规格逐项对比'
    else:
        w = re.search(r'W([\d.–]+) mm', spec)
        l = re.search(r'load ([\d,.]+ ?kg)', spec)
        rest = re.sub(r'W[\d.–]+ mm|load [\d,.]+ ?kg|[, ]', '', spec)
        if rest:
            return None
        out += ('，宽 %s mm' % w[1] if w else '') + ('，承重 %s' % l[1] if l else '')
    out += '。'
    tail = m[5]
    p = re.search(r'(?:Reference prices from|Prices from|From) (RM[\d,]+(?:\.\d+)?)( per pack)?\.', tail)
    if p:
        out += '参考价%s %s 起。' % ('每包' if p[2] else '', p[1])
        tail = tail.replace(p[0], '')
    for en, zh in (('Price on request.', '欢迎询价。'), ('Free delivery and installation in KL and Selangor.', '雪兰莪与吉隆坡免费配送及安装。'),
                   ('Ringgit quote from Primaxs.', 'Primaxs 马币报价。'), ('Exclusive distributor Primaxs.', 'Tanko 马来西亚独家总代理 Primaxs。')):
        if en in tail:
            out += zh
            tail = tail.replace(en, '')
    c = re.search(r'Choose .+', tail.strip())
    if c:
        out += '多种配置可选。'
        tail = tail.replace(c[0], '')
    return None if tail.strip() else out
