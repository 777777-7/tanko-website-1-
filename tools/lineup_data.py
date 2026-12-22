# -*- coding: utf-8 -*-
"""Words for the December 2026 line-up design: (English, Malay, Simplified Chinese).
Every load, width and count here comes from the product data on the matching page. Check there before changing one."""

# order = order on the homepage and in the Products menu. mm = real height, for the homepage line-up.
RANGES = {
 'workbench': dict(bm='meja-kerja', name=('Workbenches', 'Meja Kerja', '工作桌'), line=('Benches for assembly, repair and packing.', 'Meja untuk pemasangan, pembaikan dan pembungkusan.', '装配、维修与包装用的工作桌。')),
 'tool-cabinet': dict(bm='kabinet-alat', name=('Tool cabinets', 'Kabinet Alat', '工具柜'), line=('Drawers that lock, roll and carry weight.', 'Laci yang berkunci, beroda dan tahan berat.', '可上锁、可移动、能承重的抽屉柜。')),
 'workstation': dict(bm='stesen-kerja', name=('Workstations', 'Stesen Kerja', '工作站'), line=('A full wall of bench, storage and light.', 'Satu dinding lengkap: meja, simpanan dan lampu.', '工作台、储物与照明，组成一整面墙。')),
 'cnc-tool': dict(bm='penyimpanan-alat-cnc', name=('CNC tool storage', 'Penyimpanan Alat CNC', 'CNC 刀具存放'), line=('Holders for BT, HSK and ISO tooling.', 'Pemegang untuk alat BT, HSK dan ISO.', '适用 BT、HSK 与 ISO 刀柄。')),
 'rack': dict(bm='rak-gudang', name=('Racks', 'Rak', '货架'), line=('Mould racks and pull-out racks.', 'Rak acuan dan rak tarik keluar.', '模具架与抽拉式货架。')),
 'locker': dict(bm='loker-besi', name=('Lockers', 'Loker', '置物柜'), line=('For staff, shoes and phones.', 'Untuk pekerja, kasut dan telefon.', '存放员工物品、鞋子与手机。')),
 'parts-cabinet': dict(bm='kabinet-alat-ganti', name=('Parts cabinets', 'Kabinet Alat Ganti', '零件柜'), line=('Small parts, sorted and visible.', 'Alat ganti kecil, tersusun dan mudah dilihat.', '小零件分类清楚，一目了然。')),
 'hanger-rack': dict(bm='rak-gantung', name=('Hanger racks', 'Rak Gantung', '挂架'), line=('Tools and stock hung where you can see them.', 'Alat dan stok digantung di tempat yang mudah dilihat.', '工具与物料挂起来，随时看得见。')),
 'documents-cabinet': dict(bm='kabinet-dokumen', name=('Document cabinets', 'Kabinet Dokumen', '文件柜'), line=('A4 drawers for forms and records.', 'Laci A4 untuk borang dan rekod.', '存放表格与记录的 A4 抽屉柜。')),
 'perforated-board': dict(bm='papan-berlubang', name=('Perforated boards', 'Papan Berlubang', '洞洞板'), line=('Boards, hooks and bins for any wall.', 'Papan, cangkuk dan bin untuk mana-mana dinding.', '适合任何墙面的洞洞板、挂钩与料盒。')),
 'household-items': dict(bm='perkakas-rumah', name=('Chests of drawers', 'Almari Laci', '抽屉柜'), line=('Steel drawers for home and office.', 'Laci besi untuk rumah dan pejabat.', '家用与办公的钢制抽屉柜。')),
}
LINEUP = [  # key, height in mm, short label
 ('cnc-tool', 1780, ('CNC storage', 'Simpanan CNC', 'CNC 刀具柜')), ('workbench', 1365, ('Workbenches', 'Meja kerja', '工作桌')),
 ('tool-cabinet', 986, ('Tool cabinets', 'Kabinet alat', '工具柜')), ('rack', 1750, ('Racks', 'Rak', '货架')),
 ('locker', 1070, ('Lockers', 'Loker', '置物柜')), ('hanger-rack', 1121, ('Hanger racks', 'Rak gantung', '挂架')),
]

# range -> [(url, photo, name, line, (fact, fact))]
KINDS = {
 'workbench': [
  ('/workbench/heavy-duty/', 'wb-heavy-duty', ('Heavy Duty', 'Heavy Duty', '重型'), ('For vises, presses and engine work.', 'Untuk ragum, mesin tekan dan kerja enjin.', '适合装台虎钳、压机与引擎维修。'), (('Up to 2,000 kg', 'Sehingga 2,000 kg', '承重可达 2,000 kg'), ('1224 to 2100 mm wide', 'Lebar 1224 hingga 2100 mm', '宽 1224 至 2100 mm'))),
  ('/workbench/professional/', 'wb-professional', ('Professional', 'Professional', '专业型'), ('The everyday bench. Add drawers, a panel, sockets and light.', 'Meja harian. Tambah laci, panel, soket dan lampu.', '日常首选，可加抽屉、背板、插座与照明。'), (('Up to 600 kg', 'Sehingga 600 kg', '承重可达 600 kg'), ('1500 or 1800 mm wide', 'Lebar 1500 atau 1800 mm', '宽 1500 或 1800 mm'))),
  ('/workbench/performance/', 'wb-performance', ('Performance', 'Performance', '高效型'), ('A lighter bench for assembly and packing.', 'Meja lebih ringan untuk pemasangan dan pembungkusan.', '较轻便，适合装配与包装。'), (('Black or white frame', 'Rangka hitam atau putih', '黑色或白色桌架'), ('1200 or 1500 mm wide', 'Lebar 1200 atau 1500 mm', '宽 1200 或 1500 mm'))),
  ('/workbench/stainless-steel/', 'wb-stainless-steel', ('Stainless Steel', 'Keluli Tahan Karat', '不锈钢'), ('Wipes clean for food, pharma and labs.', 'Mudah dilap untuk makanan, farmasi dan makmal.', '易擦洗，适合食品、制药与实验室。'), (('Up to 600 kg', 'Sehingga 600 kg', '承重可达 600 kg'), ('1217 to 1821 mm wide', 'Lebar 1217 hingga 1821 mm', '宽 1217 至 1821 mm'))),
  ('/workbench/hexagonal/', 'wb-hexagonal', ('Hexagonal', 'Heksagon', '六角型'), ('Six people around one bench.', 'Enam orang di satu meja.', '六人共用一张工作桌。'), (('Up to 600 kg', 'Sehingga 600 kg', '承重可达 600 kg'), ('2500 mm across', 'Lebar 2500 mm', '宽 2500 mm'))),
  ('/workbench/packing-station/', 'wb-packing-station', ('Packing Station', 'Stesen Pembungkusan', '包装台'), ('Paper roll, shelf and drawers within reach.', 'Gulungan kertas, rak dan laci dalam capaian.', '卷纸、层板与抽屉伸手可及。'), (('Roll holder and shelf', 'Pemegang gulungan dan rak', '卷纸架与层板'), ('1500 mm wide', 'Lebar 1500 mm', '宽 1500 mm'))),
  ('/workbench/workbench-accessories/', 'wb-workbench-accessories', ('Accessories', 'Aksesori', '配件'), ('Vises, stools and lights for the bench.', 'Ragum, kerusi dan lampu untuk meja anda.', '台虎钳、工作椅与照明灯。'), ()),
 ],
 'tool-cabinet': [
  ('/tool-cabinet/standard-tool-cabinet/', 'tc-standard-tool-cabinet', ('Standard', 'Standard', '标准型'), ('Lockable drawers for hand tools.', 'Laci berkunci untuk alatan tangan.', '可上锁抽屉，收纳手工具。'), (('45 kg per drawer', '45 kg setiap laci', '每个抽屉承重 45 kg'), ('Fixed or on castors', 'Tetap atau beroda', '固定式或带脚轮'))),
  ('/tool-cabinet/heavy-duty-tool-cabinet/', 'tc-heavy-duty-tool-cabinet', ('Heavy Duty', 'Heavy Duty', '重型'), ('Deep drawers for dies, parts and heavy tooling.', 'Laci dalam untuk acuan, alat ganti dan perkakas berat.', '深抽屉，存放模具、零件与重型工具。'), (('100 kg per drawer, 200 kg per T drawer', '100 kg setiap laci, 200 kg setiap laci T', '标准抽屉 100 kg，T 型抽屉 200 kg'), ('700, 1000 or 1200 mm tall', 'Tinggi 700, 1000 atau 1200 mm', '高 700、1000 或 1200 mm'))),
  ('/tool-cabinet/trolley/', 'tc-trolley', ('Trolley', 'Troli', '工具推车'), ('Take the tools to the job.', 'Bawa alat terus ke tempat kerja.', '把工具推到工作现场。'), (('Castors rated to 400 kg', 'Roda tahan sehingga 400 kg', '脚轮承重 400 kg'), ('Shelves, drawers or stainless steel', 'Rak, laci atau keluli tahan karat', '层板、抽屉或不锈钢款'))),
  ('/tool-cabinet/tilt-out-bins-cart/', 'tc-tilt-out-bins-cart', ('Tilt-Out Bin Cart', 'Troli Bin Condong', '斜口料盒推车'), ('Small parts that tilt out to your hand.', 'Alat ganti kecil yang condong keluar ke tangan anda.', '料盒向外倾斜，小零件随手可取。'), (('Bins tilt 50°', 'Bin condong 50°', '料盒倾斜 50°'), ('Castors rated to 400 kg', 'Roda tahan sehingga 400 kg', '脚轮承重 400 kg'))),
 ],
 'workstation': [
  ('/workstation/professional/', 'ws-professional', ('Professional', 'Professional', '专业型'), ('Black cabinets, tool wall, sockets and light in one run.', 'Kabinet hitam, dinding alat, soket dan lampu dalam satu barisan.', '黑色柜体、工具墙、插座与照明一体成排。'), (('620 to 3660 mm wide', 'Lebar 620 hingga 3660 mm', '宽 620 至 3660 mm'), ('12 lines that fit together', '12 siri yang boleh digabungkan', '12 个系列，自由组合'))),
  ('/workstation/classic/', 'ws-classic', ('Classic', 'Classic', '经典型'), ('The same idea in light grey steel.', 'Konsep yang sama dalam keluli kelabu cerah.', '同样的组合概念，浅灰色钢材。'), (('600 to 3000 mm wide', 'Lebar 600 hingga 3000 mm', '宽 600 至 3000 mm'), ('10 lines that fit together', '10 siri yang boleh digabungkan', '10 个系列，自由组合'))),
 ],
 'cnc-tool': [
  ('/cnc-tool/cnc-tool-cabinet/', 'cn-cnc-tool-cabinet', ('Drawer cabinet', 'Kabinet laci', '抽屉式刀具柜'), ('Holders stand upright in drawers that lock.', 'Pemegang alat berdiri tegak dalam laci berkunci.', '刀柄直立存放于可上锁抽屉内。'), (('200 kg per T drawer', '200 kg setiap laci T', 'T 型抽屉承重 200 kg'), ('Fixed or on castors', 'Tetap atau beroda', '固定式或带脚轮'))),
  ('/cnc-tool/cnc-trolley/', 'cn-cnc-trolley', ('Trolley', 'Troli', '刀具推车'), ('Bring the next set of holders to the machine.', 'Bawa set pemegang seterusnya ke mesin.', '把下一组刀柄推到机台旁。'), (('Castors rated to 400 kg', 'Roda tahan sehingga 400 kg', '脚轮承重 400 kg'), ('3 sizes', '3 saiz', '3 种尺寸'))),
  ('/cnc-tool/cnc-tool-cabinet-with-door/', 'cn-cnc-tool-cabinet-with-door', ('Cabinet with doors', 'Kabinet berpintu', '带门刀具柜'), ('Holders on racks behind doors that lock.', 'Pemegang alat di rak, di sebalik pintu berkunci.', '刀柄置于架上，柜门可上锁。'), (('900 to 910 mm wide', 'Lebar 900 hingga 910 mm', '宽 900 至 910 mm'), ('Solid or window doors', 'Pintu penuh atau bertingkap', '实心门或视窗门'))),
 ],
 'rack': [
  ('/rack/mould-rack/', 'rk-mould-rack', ('Mould rack', 'Rak acuan', '模具架'), ('Pull the shelf out, lift the mould straight up.', 'Tarik rak keluar, angkat acuan terus ke atas.', '抽出层架，模具垂直吊起。'), (('1,000 kg per shelf', '1,000 kg setiap rak', '每层承重 1,000 kg'), ('Optional 500 kg hoist rail', 'Rel angkat 500 kg pilihan', '可选 500 kg 吊轨'))),
  ('/rack/pull-out-rack/', 'rk-pull-out-rack', ('Pull-out rack', 'Rak tarik keluar', '抽拉式货架'), ('Shelves that slide out for tools and jigs.', 'Rak yang boleh ditarik untuk alat dan jig.', '层板可拉出，存取工具与治具。'), (('80 kg per shelf', '80 kg setiap rak', '每层承重 80 kg'), ('Links side by side', 'Boleh disambung bersebelahan', '可并排连接'))),
 ],
 'hanger-rack': [
  ('/hanger-rack/hanger-rack/', 'hr-hanger-rack', ('Hanger rack', 'Rak gantung', '挂架'), ('A tool wall you can stand anywhere, or wheel around.', 'Dinding alat yang boleh diletakkan di mana-mana atau ditolak.', '可随处摆放或推动的工具墙。'), (('Single or double-sided', 'Satu atau dua muka', '单面或双面'), ('Stand-alone or mobile', 'Berdiri sendiri atau beroda', '固定式或移动式'))),
  ('/hanger-rack/display-stand/', 'hr-display-stand', ('Display stand', 'Rak pameran', '展示架'), ('Show products on shelves and hooks.', 'Pamerkan produk di atas rak dan cangkuk.', '用层板与挂钩展示产品。'), (('Drawer holds 45 kg', 'Laci tahan 45 kg', '抽屉承重 45 kg'), ('Black or white', 'Hitam atau putih', '黑色或白色'))),
 ],
 'locker': [
  ('/locker/locker-gray/', 'lk-gray', ('Grey lockers', 'Loker kelabu', '灰色置物柜'), ('The standard staff locker.', 'Loker standard untuk pekerja.', '标准员工置物柜。'), (('2 to 15 compartments', '2 hingga 15 petak', '2 至 15 格'), ('Key or combination lock', 'Kunci atau kunci kombinasi', '钥匙锁或密码锁'))),
  ('/locker/locker-white/', 'lk-white', ('White lockers', 'Loker putih', '白色置物柜'), ('With a wood top, for offices and staff rooms.', 'Dengan permukaan kayu, untuk pejabat dan bilik pekerja.', '木质台面，适合办公室与员工休息室。'), (('2 or 4 compartments', '2 atau 4 petak', '2 或 4 格'), ('Key or combination lock', 'Kunci atau kunci kombinasi', '钥匙锁或密码锁'))),
  ('/locker/fd/', 'lk-fd', ('Key-lock lockers', 'Loker kunci', '钥匙锁置物柜'), ('Many small doors in one compact block.', 'Banyak pintu kecil dalam satu blok padat.', '小巧柜体，多个小门。'), (('3 to 27 doors', '3 hingga 27 pintu', '3 至 27 门'), ('12 layouts', '12 susunan', '12 种布局'))),
  ('/locker/fc/', 'lk-fc', ('Shoe cabinets', 'Kabinet kasut', '鞋柜'), ('For factories, cleanrooms and surau.', 'Untuk kilang, bilik bersih dan surau.', '适合工厂、无尘室与祈祷室。'), (('3 to 27 doors', '3 hingga 27 pintu', '3 至 27 门'), ('Desktop top and legs optional', 'Permukaan meja dan kaki pilihan', '台面与柜脚可选'))),
  ('/locker/fe/', 'lk-fe', ('Phone lockers', 'Loker telefon', '手机柜'), ('Phones stay outside the production floor.', 'Telefon disimpan di luar lantai pengeluaran.', '手机不带进生产区。'), (('20 or 30 key-locked drawers', '20 atau 30 laci berkunci', '20 或 30 个带锁抽屉'), ('Fixed or on castors', 'Tetap atau beroda', '固定式或带脚轮'))),
  ('/locker/fp/', 'lk-fp', ('Changing-room bench', 'Bangku bilik salin', '更衣室长凳'), ('A steel bench to sit and change on.', 'Bangku besi untuk duduk dan menyalin pakaian.', '更衣换鞋用的钢架长凳。'), (('Holds 300 kg', 'Tahan 300 kg', '承重 300 kg'), ('1000 or 1500 mm wide', 'Lebar 1000 atau 1500 mm', '宽 1000 或 1500 mm'))),
 ],
 'parts-cabinet': [
  ('/parts-cabinet/parts-cabinet/', 'pc-parts-cabinet', ('Parts cabinet', 'Kabinet alat ganti', '零件柜'), ('See-through drawers for screws, fuses and fittings.', 'Laci lut sinar untuk skru, fius dan kelengkapan.', '透明抽屉，存放螺丝、保险丝与接头。'), (('Clear drawer fronts', 'Hadapan laci lut sinar', '透明抽屉面板'), ('450 to 904 mm wide', 'Lebar 450 hingga 904 mm', '宽 450 至 904 mm'))),
  ('/parts-cabinet/parts-bin/', 'pc-parts-bin', ('Parts bins', 'Bin alat ganti', '零件盒'), ('Open bins that stack or hang.', 'Bin terbuka yang boleh disusun atau digantung.', '开口料盒，可堆叠或悬挂。'), (('5 sizes of each', '5 saiz setiap jenis', '每款 5 种尺寸'), ('Up to 50 kg', 'Sehingga 50 kg', '承重可达 50 kg'))),
  ('/parts-cabinet/team-case/', 'pc-team-case', ('Tilt-out and team cases', 'Bin condong dan kes', '斜口盒与组合盒'), ('Clip small boxes together into a wall.', 'Cantum kotak kecil menjadi satu dinding.', '小盒相互扣合，拼成一面墙。'), (('3 drawer sizes', '3 saiz laci', '3 种抽屉尺寸'), ('See-through fronts', 'Hadapan lut sinar', '透明面板'))),
 ],
 'documents-cabinet': [
  ('/documents-cabinet/documents-cabinet/', 'dc-documents-cabinet', ('Document cabinet', 'Kabinet dokumen', '文件柜'), ('A4 drawers for forms, job cards and records.', 'Laci A4 untuk borang, kad kerja dan rekod.', '存放表格、工单与记录的 A4 抽屉。'), (('Desktop or floor-standing', 'Atas meja atau berdiri di lantai', '桌面式或落地式'), ('1 to 3 columns', '1 hingga 3 lajur', '1 至 3 列'))),
  ('/documents-cabinet/documents-tray/', 'dc-documents-tray', ('Document tray', 'Dulang dokumen', '文件盘'), ('Stacked trays for the desk.', 'Dulang bertingkat untuk meja.', '桌面叠层文件盘。'), (('A4', 'A4', 'A4'), ('260 mm wide', 'Lebar 260 mm', '宽 260 mm'))),
 ],
 'perforated-board': [
  ('/perforated-board/perforated-board/', 'pb-perforated-board', ('Boards', 'Papan', '洞洞板'), ('Steel boards for walls and benches.', 'Papan keluli untuk dinding dan meja.', '适合墙面与工作桌的钢制洞洞板。'), (('5 colours', '5 warna', '5 种颜色'), ('900 to 2100 mm wide', 'Lebar 900 hingga 2100 mm', '宽 900 至 2100 mm'))),
  ('/perforated-board/hooks/', 'pb-hooks', ('Hooks', 'Cangkuk', '挂钩'), ('Clip on, move them whenever the job changes.', 'Klip dan ubah kedudukan bila-bila masa.', '一扣即用，随时调整位置。'), (('Metal, plastic or stainless', 'Logam, plastik atau tahan karat', '金属、塑料或不锈钢'),)),
  ('/perforated-board/hangers/', 'pb-hangers', ('Bins and holders', 'Bin dan pemegang', '料盒与支架'), ('Bins, shelves and holders for each kind of tool.', 'Bin, rak dan pemegang untuk setiap jenis alat.', '各类工具专用的料盒、层板与支架。'), (('12 lines', '12 siri', '12 个系列'),)),
 ],
 'household-items': [
  ('/household-items/chest-of-drawers/', 'hh-chest-of-drawers', ('Chest of drawers', 'Almari laci', '抽屉柜'), ('A steel cabinet with a rubber wood top.', 'Kabinet besi dengan permukaan kayu getah.', '钢制柜体，橡胶木台面。'), (('35 kg per drawer', '35 kg setiap laci', '每个抽屉承重 35 kg'), ('700 or 900 mm wide', 'Lebar 700 atau 900 mm', '宽 700 或 900 mm'))),
 ],
}

UI = {
 'wa': ('WhatsApp us', 'WhatsApp kami', 'WhatsApp 联系我们'),
 'wa_ask': ('WhatsApp for a quote', 'WhatsApp untuk sebut harga', 'WhatsApp 询价'),
 'display': ('Workbenches and steel storage for industry', 'Meja kerja dan simpanan besi untuk industri', '工业工作桌与钢制储存设备'),
 'sub': ('Made by Tanko in Taiwan. Supplied and supported in Malaysia by Primaxs.', 'Buatan Tanko, Taiwan. Dibekalkan dan disokong di Malaysia oleh Primaxs.', '台湾 Tanko 制造，由 Primaxs 在马来西亚供应与服务。'),
 'explore': ('Explore the range', 'Terokai rangkaian kami', '浏览全部系列'),
 'ranges_sub': ('Eleven ranges, from workbenches to CNC tool storage.', 'Sebelas rangkaian, dari meja kerja hingga penyimpanan alat CNC.', '十一大系列，从工作桌到 CNC 刀具存放。'),
 'popular': ('New and popular', 'Baharu dan popular', '新品与热门产品'),
 'industries': ('Industries we serve across Malaysia', 'Industri yang kami layani di seluruh Malaysia', '服务马来西亚各行各业'),
 'why': ('A local channel for a Taiwan catalogue', 'Saluran tempatan untuk katalog Taiwan', '台湾产品，本地服务'),
 'questions': ('Questions buyers ask', 'Soalan lazim pembeli', '买家常问的问题'),
 'which': ('Which kind do you need?', 'Jenis mana yang anda perlukan?', '你需要哪一种？'),
 'all_models': ('Every model', 'Semua model', '全部型号'),
 'more': ('Sizes, prices and advice', 'Saiz, harga dan panduan', '尺寸、价格与选购建议'),
 'about': ('About this range', 'Tentang rangkaian ini', '关于此系列'),
 'models': ('models', 'model', '款'),
 'choose_model': ('Choose a model', 'Pilih model', '选择型号'),

}
