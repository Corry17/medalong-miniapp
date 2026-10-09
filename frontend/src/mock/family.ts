/**
 * 家属端静态 Mock 数据（对应线上 HTML 写死内容 + JS 内常量）。
 * 与线上 0929 版一致；无 pinia，页面直接引用或经 utils/api.ts 读取。
 */
import type {
  AppNotification,
  ArchiveRow,
  ChatMsg,
  ConsultFamilyCard,
  DateOption,
  FamilyCardData,
  FamilyDetailData,
  LogEntry,
  ObservationGroup,
  PlanOption,
  RemindItem,
  SummaryMedication,
  SupplementFriend,
  UserProfile,
  VisitStage,
} from '@/types/family'

/* ================= 首页 ================= */
export const mockHome = {
  greeting: '下午好，小敏',
  heroTitle: '明天 9月16日（周二）',
  heroSub: '2位家人 · 2个科室预约',
  visits: [
    {
      time: '09:30',
      avatarText: '妈',
      name: '王秀兰',
      relation: '母亲',
      detail: '老年医学科 · 张明主任',
      primary: true,
    },
    {
      time: '16:30',
      avatarText: '爸',
      name: '王建国',
      relation: '父亲',
      detail: '心内科 · 李华主任 · 高血压随访',
    },
  ],
  todoTitle: '待办',
  todoSub: '2项医嘱待核对 · 1个问题没问',
}

/* ================= 伴诊 ================= */
export const mockDateOptions: DateOption[] = [
  { id: 'd1', label: '9/12', sub: '已过' },
  { id: 'd2', label: '9/16', sub: '明天', selected: true },
  { id: 'd3', label: '9/18', sub: '周四' },
  { id: 'd4', label: '9/23', sub: '周二' },
  { id: 'd5', label: '10月', sub: '' },
]

export const mockConsultFamilyCard: ConsultFamilyCard = {
  familyName: '爸妈家',
  familySub: '2 位家人 · 明天 2 个就诊',
  persons: [
    { id: 'p1', label: '妈 王秀兰', sub: '09:30 老年科', selected: true },
    { id: 'p2', label: '爸 王建国', sub: '16:30 心内科' },
  ],
}

export const mockVisitStages: VisitStage[] = [
  {
    id: 'pre',
    index: '1',
    title: '诊前准备',
    desc: '协同准备 · 不慌不忙',
    kind: 'coral',
    rows: [
      {
        id: 'pre1',
        time: '16:30',
        timeTag: '今日',
        timeTagKind: 'ink3',
        title: '心内科',
        sub: '爸 王建国 · 李华主任',
        cta: '协同整理主诉',
        target: 'pre',
      },
    ],
  },
  {
    id: 'remote',
    index: '2',
    title: '诊中陪伴',
    desc: '实时陪伴 · 像你在身边',
    kind: 'green',
    rows: [
      {
        id: 'rm1',
        time: '09:30',
        timeTag: '今日',
        timeTagKind: 'green',
        title: '老年医学科',
        sub: '妈 王秀兰 · 张明主任',
        cta: '进入远程陪诊',
        target: 'remote',
      },
    ],
  },
]

export const mockArchiveRows: ArchiveRow[] = [
  {
    id: 'a1',
    iconBg: '#FFF8E1',
    iconColor: '#F59E0B',
    title: '就诊摘要 · 8月15日',
    sub: '老年医学科 · 妈 王秀兰 · 医嘱大白话 + 用药',
    target: 'summary',
  },
  {
    id: 'a2',
    iconBg: '#FFF0EB',
    iconColor: '#FF8C69',
    title: '吃药 / 复诊提醒',
    sub: '漏确认自动升级通知家人',
    badge: '3',
    target: 'reminds',
  },
  {
    id: 'a3',
    iconBg: '#F2EFEA',
    iconColor: '#9A9AAB',
    title: '历史就诊归档',
    sub: '全部科室 · 按时间线查看',
    target: 'summary',
  },
]

/* ---------- 远程陪伴：会话流 ---------- */
export const mockChatMsgs: ChatMsg[] = [
  {
    id: 'c1',
    side: 'left',
    speaker: '说话人B',
    voice: '声纹2 · 待确认',
    text: '那二甲双胍还吃吗？我吃了胃有点不舒服。',
  },
  {
    id: 'c2',
    side: 'left',
    speaker: '说话人A',
    voice: '声纹1 · 待确认',
    text: '二甲双胍 500mg 早晚随餐吃。头晕、胸闷、说话不清楚要赶紧来医院或打 120。',
  },
  {
    id: 'c3',
    side: 'right',
    head: '家属 · 悄悄话',
    text: '帮我问问医生下次什么时候复诊',
    bubble: 'whisper',
  },
  {
    id: 'c4',
    side: 'right',
    head: '玉兔AI 提醒',
    text: '已记录：二甲双胍 500mg 早晚随餐，注意头晕胸闷症状',
    bubble: 'ai',
  },
]

/* ---------- 诊前协同 ---------- */
export const mockSaidComplaint =
  '① 头晕+晨起血压偏高（约150）　② 漏服降压药数次　③ 二甲双胍胃部不适'

export const mockObservationGroups: ObservationGroup[] = [
  {
    title: '用药与身体',
    items: [
      { id: 'o1', label: '最近早上忘记吃药', value: '3 次' },
      { id: 'o2', label: '头晕 / 起身发晕', value: '本周' },
      { id: 'o3', label: '血压自测偏高', value: '约150' },
    ],
  },
  {
    title: '日常状态',
    items: [
      { id: 'o4', label: '睡眠变差', value: '易醒' },
      { id: 'o5', label: '情绪有点低', value: '少出门' },
      { id: 'o6', label: '饭量减少', value: '胃不适' },
    ],
  },
]

/* ---------- 就诊摘要 ---------- */
export const mockSummaryMedications: SummaryMedication[] = [
  {
    id: 'm1',
    name: '氨氯地平 5mg',
    usage: '每天早上 1 次，每次 1 片',
    status: 'ok',
    statusText: '已设提醒',
    iconBg: '#FFF0EB',
    iconColor: '#FF8C69',
  },
  {
    id: 'm2',
    name: '硝苯地平',
    usage: '停用，不要再吃了',
    status: 'stop',
    statusText: '停用',
    iconBg: '#F2EFEA',
    iconColor: '#9A9AAB',
  },
]

/* ---------- 提醒列表 ---------- */
export const mockReminds: RemindItem[] = [
  {
    id: 'r1',
    title: '氨氯地平 · 早上那次',
    sub: '08:00 · 妈 王秀兰 · 待确认吃了没',
    kind: 'coral',
    actionable: true,
  },
  {
    id: 'r2',
    title: '氨氯地平 · 晚上那次',
    sub: '20:00 · 妈 王秀兰',
    kind: 'coral',
  },
  {
    id: 'r3',
    title: '心内科复诊',
    sub: '明天 09:30 · 妈 王秀兰 · 已提前 1 天提醒',
    kind: 'yellow',
  },
]

/* ================= 家庭 ================= */
export const mockFamilyCards: FamilyCardData[] = [
  {
    id: 'ba',
    name: '爸妈家',
    memberCount: 3,
    visits: 2,
    current: true,
    members: [
      { name: '敏', color: '#FF8C69' },
      { name: '勇', color: '#4A90D9' },
      { name: '兰', color: '#10b981' },
    ],
  },
  {
    id: 'gongpo',
    name: '公婆家',
    memberCount: 2,
    visits: 0,
    members: [
      { name: '华', color: '#9B59B6' },
      { name: '国', color: '#F39C12' },
    ],
  },
  {
    id: 'mine',
    name: '我家',
    memberCount: 2,
    visits: 1,
    members: [
      { name: '敏', color: '#FF8C69' },
      { name: '勇', color: '#3498DB' },
    ],
  },
]

export const mockFamilyDetail: FamilyDetailData = {
  name: '爸妈家',
  countText: '3 位家人 · 本月 2 次就诊',
  members: [
    { emoji: '👩', name: '王秀兰', role: '母亲' },
    { emoji: '👨', name: '王建国', role: '父亲' },
    { emoji: '👶', name: '王小明', role: '弟弟' },
  ],
  visits: [
    {
      date: '9/16',
      name: '王秀兰',
      department: '老年医学科',
      doctor: '张明主任 · 09:30',
      status: '明天',
      statusKind: 'coral',
      desc: '年度体检报告解读，重点关注血压指标',
    },
    {
      date: '9/16',
      name: '王建国',
      department: '心内科',
      doctor: '李华主任 · 16:30',
      status: '已设提醒',
      statusKind: 'gray',
      desc: '高血压随访，调整用药方案',
    },
    {
      date: '9/23',
      name: '王秀兰',
      department: '骨科',
      doctor: '赵强主任 · 14:00',
      status: '待确认',
      statusKind: 'gray',
      desc: '膝关节复查，X 光片评估',
    },
  ],
  dataEntries: [
    {
      id: 'd1',
      title: '我的家人',
      sub: '王秀兰等 3 位家庭成员',
      iconBg: '#FFF0EB',
      iconColor: '#FF8C69',
    },
    {
      id: 'd2',
      title: '就诊记录',
      sub: '最近 9月16日 · 2 个科室',
      iconBg: '#EBF5FF',
      iconColor: '#3B82F6',
    },
    {
      id: 'd3',
      title: '家庭健康档案',
      sub: '按家庭成员区分',
      iconBg: '#E8F8F1',
      iconColor: '#10B981',
    },
  ],
}

/* ================= 我的 ================= */
export const mockProfile: UserProfile = {
  nickname: '小敏',
  planLabel: '免费体验版',
  phoneMasked: '138****3800',
  relation: '王秀兰的女儿',
  trialLeft: 1,
}

export const mockPlanOptions: PlanOption[] = [
  {
    id: 'trial',
    name: '首次体验',
    desc: '就诊卡 · 30 分钟转写家属协同 · 摘要及待办',
    price: '¥0',
    priceSuffix: ' · 免费 1 次',
  },
  {
    id: 'single',
    name: '单次就诊协同包',
    desc: '1 次就诊 · 60 分钟转写当场摘要 + 后续任务管理',
    price: '¥19.9',
    priceSuffix: '/次',
    selected: true,
  },
  {
    id: 'quarter',
    name: '家庭季度套餐',
    desc: '6 次协同 · 共 360 分钟最多 2 位患者 · 3 位协同家属',
    price: '¥99',
    priceSuffix: '/季度',
  },
  {
    id: 'year',
    name: '家庭年度套餐',
    desc: '24 次协同 · 共 1440 分钟最多 2 位患者 · 5 位协同家属',
    price: '¥299',
    priceSuffix: '/年',
  },
]

export const mockLogEntries: LogEntry[] = [
  {
    id: 'l1',
    action: '王秀兰 确认了吃药',
    detail: '氨氯地平 · 今早那次',
    time: '08:12',
    dotBg: '#FFF0EB',
    dotColor: '#FF8C69',
  },
  {
    id: 'l2',
    action: '小敏 纠正了摘要',
    detail: '氨氯地平改为每天 1 次',
    time: '昨天 20:31',
    dotBg: '#FFF3D6',
    dotColor: '#D9940A',
  },
  {
    id: 'l3',
    action: '玉兔AI 生成就诊摘要',
    detail: '老年医学科 · 8月15日',
    time: '8/15 10:02',
    dotBg: '#EBF5FF',
    dotColor: '#3B82F6',
  },
  {
    id: 'l4',
    action: '王建国 加入了「爸妈家」',
    detail: '家属成员',
    time: '8/10',
    dotBg: '#E8F8F1',
    dotColor: '#10B981',
  },
]

/* ================= 通知中心 ================= */
export const mockNotifications: AppNotification[] = [
  {
    id: 'n1',
    title: '妈妈请你协同整理主诉',
    sub: '王秀兰 · 老年医学科 09:30，就诊前一起把要说的整理好',
    time: '刚刚',
    dot: true,
    iconBg: '#FFF0EB',
    iconColor: '#FF8C69',
    target: 'pre',
  },
  {
    id: 'n2',
    title: '妈妈的就诊已开始',
    sub: '邀请你进入远程陪诊，安静陪同、像在身边',
    time: '12 分钟前',
    dot: true,
    iconBg: '#E8F8F1',
    iconColor: '#10B981',
    target: 'remote',
  },
  {
    id: 'n3',
    title: '就诊摘要已生成',
    sub: '8月15日 · 老年医学科，医嘱大白话 + 用药已整理',
    time: '1 小时前',
    dot: false,
    iconBg: '#FFF8E1',
    iconColor: '#F59E0B',
    target: 'summary',
  },
]

/* ================= 主诉补充：微信好友多选 ================= */
export const mockSupplementFriends: SupplementFriend[] = [
  { id: 'sf1', name: '王建国', relation: '父亲', avatarText: '爸' },
  { id: 'sf2', name: '王小明', relation: '弟弟', avatarText: '明' },
  { id: 'sf3', name: '李华', relation: '姑姑', avatarText: '华' },
  { id: 'sf4', name: '张敏', relation: '表妹', avatarText: '敏' },
  { id: 'sf5', name: '陈阿姨', relation: '邻居', avatarText: '陈' },
  { id: 'sf6', name: '刘医生', relation: '家庭医生', avatarText: '刘' },
]
