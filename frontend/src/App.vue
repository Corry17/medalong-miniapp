<script setup lang="ts">
import { onLaunch, onShow } from '@dcloudio/uni-app'
import { store } from '@/store/patient'
import { captureInviteToken } from '@/utils/invite'

onLaunch(() => {
  // 从家人转发的微信卡片点进来时，邀请 token 在启动参数里，先暂存等登录后消费
  captureInviteToken()
})

// 已登录时回到前台就重新拉一次：档案状态、提醒这些都在服务端变了
onShow(() => {
  if (store.state.loggedIn) void store.hydrate()
})
</script>

<style lang="scss">
/* 患者端（玉兔）全局样式域：token / 活动页 / 伴诊 / 我的 / 流程页 */
@import './styles/global.scss';
/* 家属端（嫦娥）全局样式域：变量 / 基础 / 登录门 / 二级页 / 线上四 Tab */
@import './styles/base.scss';
@import './styles/gate.scss';
@import './styles/sub.scss';
@import './styles/online.scss';
</style>
