// 类型化 Mock 数据
// 模拟来源：源 HTML <script> 中 BZ.init() 的种子数据（3 家庭 / 3 档案）
import type { Family, Visit, UserProfile, Reminder } from '@/types/patient'

/** 当前登录用户（mock） */
export const mockUser: UserProfile = {
  nick: '王阿姨',
  avatarChar: '王',
  avatarColor: 1,
  identity: 'patient',
  boundPhone: '138****6677'
}

/** 家庭列表（mock，与源 BZ 种子一致） */
export const mockFamilies: Family[] = [
  {
    id: 'wang',
    name: '我的小家',
    avatar: '🏠',
    role: '我是家长',
    isParent: true,
    joinedAt: Date.now() - 86400000 * 30,
    lastAct: Date.now() - 3600000 * 2,
    unread: 1,
    members: [
      { id: 'u1', name: '王阿姨', role: '本人', avatar: '王', access: 'parent' },
      { id: 'u2', name: '李小明（女儿）', role: '女儿', avatar: '敏', access: 'member' },
      { id: 'u3', name: '李叔叔（老伴）', role: '老伴', avatar: '李', access: 'member' }
    ]
  },
  {
    id: 'li',
    name: '李家健康',
    avatar: '👨‍👩‍👧',
    role: '我是患者',
    isParent: false,
    joinedAt: Date.now() - 86400000 * 20,
    lastAct: Date.now() - 3600000 * 26,
    unread: 0,
    members: [
      { id: 'l1', name: '李小明', role: '儿子（家长）', avatar: '李', access: 'parent' },
      { id: 'l2', name: '李秀兰', role: '母亲（本人）', avatar: '妈', access: 'member' },
      { id: 'l3', name: '李小红', role: '妹妹', avatar: '红', access: 'readonly' }
    ]
  },
  {
    id: 'zhang',
    name: '张家互助',
    avatar: '🤝',
    role: '我是家属',
    isParent: false,
    joinedAt: Date.now() - 86400000 * 10,
    lastAct: Date.now() - 86400000 * 3,
    unread: 0,
    members: [
      { id: 'z1', name: '张大姐', role: '姐姐（家长）', avatar: '张', access: 'parent' },
      { id: 'z2', name: '张叔', role: '父亲', avatar: '叔', access: 'member' },
      { id: 'z3', name: '王阿姨', role: '本人', avatar: '王', access: 'readonly' }
    ]
  }
]

/** 就诊档案（mock，与源 BZ 种子一致） */
export const mockVisits: Visit[] = [
  {
    id: 'v1',
    familyId: 'wang',
    patientId: 'self',
    patientName: '王阿姨',
    creatorName: '王阿姨',
    self: true,
    dept: '老年医学科',
    date: '今天 9:42',
    doctor: '张明主任',
    place: '三甲医院 · 门诊3楼',
    stage: 'pre',
    chief: false,
    meds: [],
    checks: [],
    summary: [],
    createdByMe: true
  },
  {
    id: 'v2',
    familyId: 'wang',
    patientId: 'self',
    patientName: '王阿姨',
    creatorName: '王阿姨',
    self: true,
    dept: '老年医学科',
    date: '9月6日',
    doctor: '张明主任',
    place: '三甲医院 · 门诊3楼',
    stage: 'done',
    chief: true,
    meds: [
      { name: '氨氯地平', dose: '10mg', freq: '每天早上 1 次', confirmed: true, note: '长期吃，不能自己停' },
      { name: '二甲双胍', dose: '500mg', freq: '早晚饭时各 1 次', confirmed: true, note: '跟着饭吃，对胃好一些' }
    ],
    checks: [],
    summary: [
      '血压控制欠佳，已把降压药调整为氨氯地平 10mg，每天早上 1 次。',
      '二甲双胍 500mg 改到饭后吃，减轻胃不舒服。',
      '下月同日复诊，复查血糖、糖化血红蛋白（空腹）。'
    ],
    createdByMe: true
  },
  {
    id: 'v3',
    familyId: 'li',
    patientId: 'l2',
    patientName: '李秀兰',
    creatorName: '李小明',
    self: false,
    dept: '内分泌科',
    date: '9月1日',
    doctor: '李华医生',
    place: '三甲医院 · 门诊2楼',
    stage: 'done',
    chief: true,
    meds: [
      { name: '二甲双胍', dose: '500mg', freq: '每日 2 次，饭后', confirmed: true, note: '' }
    ],
    checks: [],
    summary: [
      '血糖整体平稳，糖化血红蛋白比上次降了一点，方向是对的。',
      '二甲双胍维持一次一片、一天两次，都放在饭后吃。',
      '甜的、精米白面再少一点，饭后走 20 分钟，比饿肚子更有用。'
    ],
    createdByMe: false
  }
]

/** 提醒（mock） */
export const mockReminders: Reminder[] = [
  { id: 'r1', visitId: 'v2', kind: 'med', title: '早上吃氨氯地平 10mg', sub: '降压药 · 每天 1 次', src: '9月6日 张明主任诊室' },
  { id: 'r2', visitId: 'v2', kind: 'med', title: '饭后吃二甲双胍 500mg', sub: '早晚各 1 次', src: '9月6日 张明主任诊室' },
  { id: 'r3', visitId: 'v2', kind: 'follow', title: '下月同日复诊（老年医学科）', sub: '空腹 · 复查血糖、糖化血红蛋白', src: '9月6日 张明主任诊室' }
]
