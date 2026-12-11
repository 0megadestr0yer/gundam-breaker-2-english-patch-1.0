# English text for GB2's localized UI textures (index = position in loctex.json).
# A plain string = one label using the auto-detected text box.
# A list of dicts = explicit items: t text, e erase box, L layout box (defaults to e), al l/c/r,
# cap cap-height px, icon box to keep beside the text, x0 left edge for 'l'.
SKIP = {5, 7, 24, 34, 35, 37, 38, 43, 110, 111, 117}   # already English / logos / no text

LEFT = lambda i: None
S = {
 0: [dict(t='READY', e=(120, 34, 188, 57), L=(84, 34, 220, 57), al='c', cap=12)],
 1: [dict(t='OUTPUT OVERLOAD', e=(84, 24, 220, 44), L=(86, 24, 218, 44), al='c', cap=11),
     dict(t='PERFORMANCE GREATLY REDUCED', e=(77, 44, 227, 68), L=(80, 44, 224, 68), al='c', cap=12)],
 2: [dict(t='CANNOT LAUNCH', e=(112, 24, 196, 44), L=(86, 24, 218, 44), al='c', cap=11),
     dict(t='MODULE SLOTS OVER CAPACITY', e=(74, 44, 231, 68), L=(77, 44, 228, 68), al='c', cap=12)],
 3: [dict(t='CANNOT LAUNCH', e=(112, 24, 196, 44), L=(86, 24, 218, 44), al='c', cap=11),
     dict(t='GUNPLA NOT FULLY ASSEMBLED', e=(74, 44, 231, 68), L=(77, 44, 228, 68), al='c', cap=12)],
 4: [dict(t='', e=(0, 9, 33, 37)), dict(t='', e=(0, 50, 33, 79)), dict(t='', e=(0, 92, 33, 121))],
 6: [dict(t='GUNPLA NAME', e=(27, 15, 178, 41), L=(30, 15, 170, 41), al='l')],
 8: 'COLOR SETS', 9: 'GLOW COLOR', 10: 'EMBLEM 1', 11: 'EMBLEM 2', 12: 'MARKINGS',
 13: 'OVERALL GLOSS', 14: 'OVERALL METALLIC', 15: 'WASH EFFECT', 16: 'AIRBRUSH', 17: 'SCRATCHES',
 18: 'BATTLE DAMAGE', 19: 'LEG GRIME', 20: 'PATTERN', 21: 'COLOR', 22: 'GLOSS', 23: 'METALLIC',
 25: 'ARMOR', 26: 'POWER USAGE', 27: 'POWER OUTPUT', 28: 'RESPONSE', 29: 'MOVE SPEED',
 30: 'THRUSTER CAPACITY', 31: 'DASH SPEED', 32: 'PART BREAK MOD',
 33: [dict(t='', e=(0, 10, 48, 33)), dict(t='', e=(0, 52, 48, 76)), dict(t='', e=(0, 94, 48, 117))],
 36: 'FAVORITES', 39: 'WEAPON TYPE', 40: 'MODULE TYPE',
 41: [dict(t='PAINT', e=(27, 16, 88, 41), L=(30, 16, 150, 41), al='l')],
 42: [dict(t='NONE', e=(131, 4, 189, 36), L=(110, 4, 210, 36), al='c', cap=15)],
 44: [dict(t='LEFT', e=(20, 9, 54, 31), L=(19, 9, 55, 31), al='c', cap=11)],
 45: 'RETRY', 46: 'GIVE UP', 47: 'WAITING FOR LEADER...',
 48: [dict(t='RETRY TICKETS', e=(17, 6, 253, 43), L=(20, 6, 252, 43), al='l')],
 49: [dict(t='MILITARY CAMO', e=(125, 6, 262, 35), L=(128, 6, 316, 35), al='l')],
 79: [dict(t='SPLINTER CAMO', e=(125, 6, 262, 35), L=(128, 6, 316, 35), al='l')],
 85: [dict(t='DIGITAL CAMO', e=(125, 6, 262, 35), L=(128, 6, 316, 35), al='l')],
 50: 'ARMOR', 51: 'MELEE ATTACK', 52: 'RANGED ATTACK', 53: 'MODULE SLOTS', 54: 'POWER USAGE',
 55: 'TOTAL USAGE', 56: 'POWER OUTPUT', 57: 'TOTAL OUTPUT', 58: 'PHYSICAL RES.', 59: 'PHYSICAL GUARD',
 60: 'BEAM RES.', 61: 'BEAM GUARD', 62: 'RESPONSE', 63: 'MOVE SPEED', 64: 'THRUSTER', 65: 'DASH SPEED',
 66: 'MELEE POWER', 67: 'PART BREAK MOD', 68: 'BASE STATS', 69: 'TYPE', 70: 'USES',
 71: 'EX1 CHARGE TIME', 72: 'EX2 CHARGE TIME',
 73: [dict(t='SEARCH WITH THESE SETTINGS', e=(246, 12, 422, 48), L=(20, 12, 644, 48), al='c', icon=(248, 13, 281, 47))],
 74: [dict(t='CREATE WITH THESE SETTINGS', e=(246, 12, 422, 48), L=(20, 12, 644, 48), al='c', icon=(248, 13, 281, 47))],
 75: [dict(t='CHANGE TO THESE SETTINGS', e=(246, 12, 422, 48), L=(20, 12, 644, 48), al='c', icon=(248, 13, 281, 47))],
 80: [dict(t='CARRY OVER', e=(234, 12, 326, 48), L=(20, 12, 532, 48), al='c', icon=(236, 13, 269, 47))],
 81: [dict(t='CARRY OVER', e=(234, 12, 326, 48), L=(20, 12, 532, 48), al='c', icon=(236, 13, 269, 47))],
 82: [dict(t='APPLY LOADOUT', e=(210, 12, 347, 48), L=(20, 12, 532, 48), al='c', icon=(212, 13, 245, 47))],
 83: [dict(t='APPLY LOADOUT', e=(210, 12, 347, 48), L=(20, 12, 532, 48), al='c', icon=(212, 13, 245, 47))],
 76: [dict(t='PHOTO', e=(27, 16, 88, 41), L=(30, 16, 150, 41), al='l')],
 84: [dict(t='MODIFY', e=(27, 16, 88, 41), L=(30, 16, 150, 41), al='l')],
 96: [dict(t='BUILD WEAPON', e=(27, 16, 133, 41), L=(30, 16, 150, 41), al='l')],
 97: [dict(t='ASSEMBLE', e=(27, 16, 88, 41), L=(30, 16, 150, 41), al='l')],
 77: [dict(t='DOWNLOAD SAVE DATA', e=(58, 17, 198, 47), L=(12, 17, 244, 47), al='c')],
 78: [dict(t='UPLOAD SAVE DATA', e=(58, 17, 198, 47), L=(12, 17, 244, 47), al='c')],
 88: [dict(t='FREE', e=(64, 22, 108, 42), L=(56, 22, 116, 42), al='c')],
 89: [dict(t='FREE', e=(48, 18, 92, 38), L=(40, 18, 100, 38), al='c')],
 90: 'MIN RANK', 91: 'MAX RANK', 92: 'PLAY STYLE', 93: 'PASSWORD',
 94: [dict(t='PASSWORD', e=(3, 7, 62, 33), L=(5, 7, 118, 33), al='l'),
      dict(t='OPTIONAL', e=(119, 13, 184, 35), L=(120, 13, 182, 35), al='r')],
 95: [dict(t='HANGAR NOTE', e=(2, 11, 108, 37), L=(5, 11, 182, 37), al='l'),
      dict(t='OPTIONAL', e=(118, 37, 184, 57), L=(120, 37, 182, 57), al='r')],
 98: [dict(t='ENEMY ACE HAS APPEARED!', e=(86, 18, 354, 44), L=(60, 18, 388, 44), al='c')],
 99: [dict(t='UNLIMITED', e=(55, 2, 128, 21), L=(4, 2, 126, 21), al='r')],
 100: [dict(t='COST INDEX', e=(39, 2, 128, 21), L=(4, 2, 126, 21), al='r')],
 101: [dict(t='LIMITED USES', e=(39, 2, 128, 21), L=(4, 2, 126, 21), al='r')],
 102: 'SKIP EVENTS', 103: 'VOICE CHAT', 104: 'BRIGHTNESS', 105: 'HORIZONTAL CAMERA', 106: 'VERTICAL CAMERA',
 107: 'CAMERA SPEED', 108: 'AIM SENSITIVITY', 109: 'VIBRATION', 112: 'VOICE', 113: 'MOVIES',
 114: 'UPLOAD', 115: 'DOWNLOAD',
 116: [dict(t='PROCEED TO THE NEXT AREA', e=(70, 19, 266, 44), L=(40, 19, 296, 44), al='c')],
 118: [dict(t='MISSION COMPLETE! RETURN NOW!', e=(60, 19, 270, 44), L=(30, 19, 306, 44), al='c')],
 119: [dict(t='BEGIN OPERATION!', e=(90, 19, 240, 44), L=(40, 19, 296, 44), al='c')],
 120: [dict(t='POINTS LEFT', e=(16, 9, 102, 31), L=(6, 9, 114, 31), al='c')],
}

# controller diagrams: left labels end before the ']' at x~131, right labels start after '[' at x~396
def _diag(left, right):
    items = []
    for y, t in left: items.append(dict(t=t, e=(0, y - 4, 131, y + 20), L=(2, y - 2, 129, y + 18), al='r', clear=1))
    for y, t in right: items.append(dict(t=t, e=(398, y - 4, 512, y + 20), L=(400, y - 2, 510, y + 18), al='l', clear=1))
    return items
S[86] = _diag([(14, 'RADIO CHAT'), (44, 'SHOT MODE'), (74, 'SHOOT'), (164, 'SWITCH OPTION'), (224, 'MOVE')],
              [(14, 'MENU'), (44, 'LOCK-ON MODE'), (74, 'GUARD'), (104, 'MELEE A'), (134, 'MELEE B'),
               (164, 'OPTION WEAPON'), (194, 'JUMP / DASH'), (224, 'CAMERA')])
S[87] = _diag([(14, 'LOCK-ON MODE'), (44, 'SHOT MODE'), (74, 'SHOOT'), (134, 'SWITCH OPTION'), (164, 'MOVE'), (224, 'AWAKEN')],
              [(14, 'GUARD'), (44, 'MELEE A'), (74, 'MELEE B'), (104, 'OPTION WEAPON'), (134, 'JUMP / DASH'),
               (164, 'CAMERA'), (194, 'MENU'), (224, 'RADIO CHAT')])
