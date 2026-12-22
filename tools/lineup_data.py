# -*- coding: utf-8 -*-
"""Order, photos and links for the December 2026 line-up design. No page text lives here: every heading, name and
description on the pages is the original wording (owner's rule, 22 Dec 2026: change the design, never the content)."""

# English range -> Malay range. Order = order on the homepage and in the Products menu.
RANGES = {
    'workbench': 'meja-kerja',
    'tool-cabinet': 'kabinet-alat',
    'workstation': 'stesen-kerja',
    'cnc-tool': 'penyimpanan-alat-cnc',
    'rack': 'rak-gudang',
    'locker': 'loker-besi',
    'parts-cabinet': 'kabinet-alat-ganti',
    'hanger-rack': 'rak-gantung',
    'documents-cabinet': 'kabinet-dokumen',
    'perforated-board': 'papan-berlubang',
    'household-items': 'perkakas-rumah',
}
# homepage line-up: range, real height in mm
LINEUP = [('cnc-tool', 1780), ('workbench', 1365), ('tool-cabinet', 986), ('rack', 1750), ('locker', 1070), ('hanger-rack', 1121)]

# range -> [(link, photo in docs/assets/range/)]
KINDS = {
    'workbench': [
        ('/workbench/heavy-duty/', 'wb-heavy-duty'),
        ('/workbench/professional/', 'wb-professional'),
        ('/workbench/performance/', 'wb-performance'),
        ('/workbench/stainless-steel/', 'wb-stainless-steel'),
        ('/workbench/hexagonal/', 'wb-hexagonal'),
        ('/workbench/packing-station/', 'wb-packing-station'),
        ('/workbench/workbench-accessories/', 'wb-workbench-accessories'),
    ],
    'tool-cabinet': [
        ('/tool-cabinet/standard-tool-cabinet/', 'tc-standard-tool-cabinet'),
        ('/tool-cabinet/heavy-duty-tool-cabinet/', 'tc-heavy-duty-tool-cabinet'),
        ('/tool-cabinet/trolley/', 'tc-trolley'),
        ('/tool-cabinet/tilt-out-bins-cart/', 'tc-tilt-out-bins-cart'),
    ],
    'workstation': [
        ('/workstation/professional/', 'ws-professional'),
        ('/workstation/classic/', 'ws-classic'),
    ],
    'cnc-tool': [
        ('/cnc-tool/cnc-tool-cabinet/', 'cn-cnc-tool-cabinet'),
        ('/cnc-tool/cnc-trolley/', 'cn-cnc-trolley'),
        ('/cnc-tool/cnc-tool-cabinet-with-door/', 'cn-cnc-tool-cabinet-with-door'),
    ],
    'rack': [
        ('/rack/mould-rack/', 'rk-mould-rack'),
        ('/rack/pull-out-rack/', 'rk-pull-out-rack'),
    ],
    'hanger-rack': [
        ('/hanger-rack/hanger-rack/', 'hr-hanger-rack'),
        ('/hanger-rack/display-stand/', 'hr-display-stand'),
    ],
    'locker': [
        ('/locker/locker-gray/', 'lk-gray'),
        ('/locker/locker-white/', 'lk-white'),
        ('/locker/fd/', 'lk-fd'),
        ('/locker/fc/', 'lk-fc'),
        ('/locker/fe/', 'lk-fe'),
        ('/locker/fp/', 'lk-fp'),
    ],
    'parts-cabinet': [
        ('/parts-cabinet/parts-cabinet/', 'pc-parts-cabinet'),
        ('/parts-cabinet/parts-bin/', 'pc-parts-bin'),
        ('/parts-cabinet/team-case/', 'pc-team-case'),
    ],
    'documents-cabinet': [
        ('/documents-cabinet/documents-cabinet/', 'dc-documents-cabinet'),
        ('/documents-cabinet/documents-tray/', 'dc-documents-tray'),
    ],
    'perforated-board': [
        ('/perforated-board/perforated-board/', 'pb-perforated-board'),
        ('/perforated-board/hooks/', 'pb-hooks'),
        ('/perforated-board/hangers/', 'pb-hangers'),
    ],
    'household-items': [
        ('/household-items/chest-of-drawers/', 'hh-chest-of-drawers'),
    ],
}

# the only new words: the WhatsApp buttons and the price line on product pages (English, Malay, Chinese)
UI = {
    'wa': ('WhatsApp us', 'WhatsApp kami', 'WhatsApp 联系我们'),
    'wa_ask': ('WhatsApp for a quote', 'WhatsApp untuk sebut harga', 'WhatsApp 询价'),
    'price_note': ('(guide price — final quotation on request)', None, '（参考价，最终价格以报价单为准）'),
    'price_ask': ('Price on request', None, '价格请询问'),
}
