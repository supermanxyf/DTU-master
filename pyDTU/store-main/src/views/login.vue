<template>
  <div class="login-container">
    <h2>App Store</h2>
    <div class="login-wrapper">
      <el-card class="login-card" shadow="hover">
        <el-tabs v-model="activeTab" class="login-tabs" @tab-click="handleTabClick">
          <!-- 登录标签页 -->
          <el-tab-pane label="登录" name="login">
            <el-form ref="loginRef" :model="loginForm" :rules="loginRules" class="login-form">
              <el-form-item prop="email">
                <el-input
                  v-model="loginForm.email"
                  type="email"
                  size="large"
                  auto-complete="off"
                  placeholder="请输入邮箱地址"
                >
                  <template #prefix>
                    <el-icon><Message /></el-icon>
                  </template>
                </el-input>
              </el-form-item>

              <el-form-item prop="password">
                <el-input
                  v-model="loginForm.password"
                  type="password"
                  size="large"
                  auto-complete="off"
                  placeholder="请输入密码"
                  show-password
                  @keyup.enter="handleLogin"
                >
                  <template #prefix>
                    <el-icon><Lock /></el-icon>
                  </template>
                </el-input>
              </el-form-item>

              <el-form-item prop="captcha" v-if="captchaEnabled">
                <div class="captcha-container">
                  <el-input
                    v-model="loginForm.captcha"
                    size="large"
                    auto-complete="off"
                    placeholder="请输入验证码"
                    class="captcha-input"
                    @keyup.enter="handleLogin"
                  >
                    <template #prefix>
                      <el-icon><Key /></el-icon>
                    </template>
                  </el-input>
                  <div class="captcha-image" @click="refreshCaptcha">
                    <img :src="captchaUrl" alt="验证码" />
                    <div class="refresh-tip">点击刷新</div>
                  </div>
                </div>
              </el-form-item>

              <div class="login-options">
                <el-checkbox v-model="loginForm.rememberMe">记住密码</el-checkbox>
                <el-link type="primary" @click="showForgotPassword">忘记密码？</el-link>
              </div>

              <el-form-item>
                <el-button
                  :loading="loading"
                  size="large"
                  type="primary"
                  class="login-button"
                  @click="handleLogin"
                >
                  <span v-if="!loading">登 录</span>
                  <span v-else>登 录 中...</span>
                </el-button>
              </el-form-item>
            </el-form>
          </el-tab-pane>

          <!-- 注册标签页 -->
          <el-tab-pane label="注册" name="register">
            <el-form ref="registerRef" :model="registerForm" :rules="registerRules" class="register-form">
              <el-form-item prop="email">
                <el-input
                  v-model="registerForm.email"
                  type="email"
                  size="large"
                  auto-complete="off"
                  placeholder="请输入邮箱地址"
                >
                  <template #prefix>
                    <el-icon><Message /></el-icon>
                  </template>
                </el-input>
              </el-form-item>

              <el-form-item prop="emailCode">
                <div class="email-code-container">
                  <el-input
                    v-model="registerForm.emailCode"
                    size="large"
                    auto-complete="off"
                    placeholder="请输入邮箱验证码"
                    class="email-code-input"
                  >
                    <template #prefix>
                      <el-icon><ChatDotRound /></el-icon>
                    </template>
                  </el-input>
                  <el-button
                    :disabled="emailCodeDisabled"
                    size="large"
                    class="send-code-btn"
                    @click="sendEmailCode"
                  >
                    {{ emailCodeText }}
                  </el-button>
                </div>
              </el-form-item>

              <el-form-item prop="password">
                <el-input
                  v-model="registerForm.password"
                  type="password"
                  size="large"
                  auto-complete="off"
                  placeholder="请输入密码"
                  show-password
                >
                  <template #prefix>
                    <el-icon><Lock /></el-icon>
                  </template>
                </el-input>
              </el-form-item>

              <el-form-item prop="confirmPassword">
                <el-input
                  v-model="registerForm.confirmPassword"
                  type="password"
                  size="large"
                  auto-complete="off"
                  placeholder="请再次输入密码"
                  show-password
                  @keyup.enter="handleRegister"
                >
                  <template #prefix>
                    <el-icon><Lock /></el-icon>
                  </template>
                </el-input>
              </el-form-item>

              <el-form-item>
                <el-button
                  :loading="registerLoading"
                  size="large"
                  type="primary"
                  class="register-button"
                  @click="handleRegister"
                >
                  <span v-if="!registerLoading">注 册</span>
                  <span v-else>注 册 中...</span>
                </el-button>
              </el-form-item>
            </el-form>
          </el-tab-pane>
        </el-tabs>

        <!-- 底部链接 -->
        <div class="card-footer" v-if="activeTab === 'login'">
          <span>没有账号？</span>
          <el-link type="primary" @click="activeTab = 'register'">立即注册</el-link>
        </div>
        <div class="card-footer" v-else>
          <span>已有账号？</span>
          <el-link type="primary" @click="activeTab = 'login'">立即登录</el-link>
        </div>
      </el-card>
    </div>

    <!-- 忘记密码对话框 -->
    <el-dialog
      v-model="forgotPasswordVisible"
      title="忘记密码"
      width="400px"
      :close-on-click-modal="false"
    >
      <el-form ref="forgotPasswordRef" :model="forgotPasswordForm" :rules="forgotPasswordRules">
        <el-form-item prop="email">
          <el-input
            v-model="forgotPasswordForm.email"
            type="email"
            size="large"
            placeholder="请输入注册邮箱"
          >
            <template #prefix>
              <el-icon><Message /></el-icon>
            </template>
          </el-input>
        </el-form-item>

        <el-form-item prop="emailCode">
          <div class="email-code-container">
            <el-input
              v-model="forgotPasswordForm.emailCode"
              size="large"
              placeholder="请输入邮箱验证码"
              class="email-code-input"
            >
              <template #prefix>
                <el-icon><ChatDotRound /></el-icon>
              </template>
            </el-input>
            <el-button
              :disabled="forgotEmailCodeDisabled"
              size="large"
              class="send-code-btn"
              @click="sendForgotEmailCode"
            >
              {{ forgotEmailCodeText }}
            </el-button>
          </div>
        </el-form-item>

        <el-form-item prop="newPassword">
          <el-input
            v-model="forgotPasswordForm.newPassword"
            type="password"
            size="large"
            placeholder="请输入新密码"
            show-password
          >
            <template #prefix>
              <el-icon><Lock /></el-icon>
            </template>
          </el-input>
        </el-form-item>

        <el-form-item prop="confirmNewPassword">
          <el-input
            v-model="forgotPasswordForm.confirmNewPassword"
            type="password"
            size="large"
            placeholder="请再次输入新密码"
            show-password
          >
            <template #prefix>
              <el-icon><Lock /></el-icon>
            </template>
          </el-input>
        </el-form-item>
      </el-form>

      <template #footer>
        <span class="dialog-footer">
          <el-button @click="forgotPasswordVisible = false">取消</el-button>
          <el-button type="primary" :loading="resetPasswordLoading" @click="handleResetPassword">
            重置密码
          </el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, getCurrentInstance, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Message, Lock, Key, ChatDotRound } from '@element-plus/icons-vue'
import { getCodeImg, login, register } from "@/api/login"
import Cookies from "js-cookie"
import { encrypt, decrypt } from "@/utils/jsencrypt"
import useUserStore from '@/store/modules/user'
import { setToken } from "@/utils/auth.js"

const userStore = useUserStore()
const route = useRoute()
const router = useRouter()
const { proxy } = getCurrentInstance()

// 当前激活的标签页
const activeTab = ref('login')

// 登录表单
const loginForm = ref({
  email: '',
  password: '',
  captcha: '',
  rememberMe: false,
  uuid: ''
})

// 注册表单
const registerForm = ref({
  email: '',
  emailCode: '',
  password: '',
  confirmPassword: ''
})

// 忘记密码表单
const forgotPasswordForm = ref({
  email: '',
  emailCode: '',
  newPassword: '',
  confirmNewPassword: ''
})

// 验证规则
const loginRules = {
  email: [
    { required: true, message: '请输入邮箱地址', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 20, message: '密码长度必须介于 6 和 20 之间', trigger: 'blur' }
  ],
  captcha: [
    { required: true, message: '请输入验证码', trigger: 'blur' }
  ]
}

// 密码确认验证
const validateConfirmPassword = (rule, value, callback) => {
  if (value !== registerForm.value.password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const validateConfirmNewPassword = (rule, value, callback) => {
  if (value !== forgotPasswordForm.value.newPassword) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const registerRules = {
  email: [
    { required: true, message: '请输入邮箱地址', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ],
  emailCode: [
    { required: true, message: '请输入邮箱验证码', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 20, message: '密码长度必须介于 6 和 20 之间', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请再次输入密码', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' }
  ]
}

const forgotPasswordRules = {
  email: [
    { required: true, message: '请输入邮箱地址', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ],
  emailCode: [
    { required: true, message: '请输入邮箱验证码', trigger: 'blur' }
  ],
  newPassword: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, max: 20, message: '密码长度必须介于 6 和 20 之间', trigger: 'blur' }
  ],
  confirmNewPassword: [
    { required: true, message: '请再次输入新密码', trigger: 'blur' },
    { validator: validateConfirmNewPassword, trigger: 'blur' }
  ]
}

// 状态变量
const loading = ref(false)
const registerLoading = ref(false)
const resetPasswordLoading = ref(false)
const captchaEnabled = ref(true)
const captchaUrl = ref('')
const forgotPasswordVisible = ref(false)

// 邮箱验证码相关
const emailCodeDisabled = ref(false)
const emailCodeText = ref('获取验证码')
const emailCodeCountdown = ref(0)

const forgotEmailCodeDisabled = ref(false)
const forgotEmailCodeText = ref('获取验证码')
const forgotEmailCodeCountdown = ref(0)

const redirect = ref(undefined)

watch(route, (newRoute) => {
  redirect.value = newRoute.query && newRoute.query.redirect
}, { immediate: true })

// 方法
const handleTabClick = (tab) => {
  // 切换标签页时重置表单
  if (tab.name === 'login') {
    resetLoginForm()
  } else if (tab.name === 'register') {
    resetRegisterForm()
  }
}

// 登录处理
const handleLogin = () => {
  proxy.$refs.loginRef.validate(valid => {
    if (valid) {
      loading.value = true

      // 模拟登录API调用
      setTimeout(() => {
        // 勾选了需要记住密码设置在 cookie 中
        if (loginForm.value.rememberMe) {
          Cookies.set("email", loginForm.value.email, { expires: 30 })
          Cookies.set("password", encrypt(loginForm.value.password), { expires: 30 })
          Cookies.set("rememberMe", loginForm.value.rememberMe, { expires: 30 })
        } else {
          // 否则移除
          Cookies.remove("email")
          Cookies.remove("password")
          Cookies.remove("rememberMe")
        }

        setToken("xxxxxxxxxxxxxxxxxxxxxxxxxxxx")
        ElMessage.success('登录成功')
        router.push(redirect.value || "/index")
        loading.value = false
      }, 1000)

      // 实际API调用代码（注释掉的部分可以根据实际API进行调整）
      // const loginData = {
      //   email: loginForm.value.email,
      //   password: loginForm.value.password,
      //   captcha: loginForm.value.captcha,
      //   uuid: loginForm.value.uuid
      // }
      //
      // login(loginData).then(() => {
      //   // 处理登录成功逻辑
      // }).catch(() => {
      //   loading.value = false
      //   if (captchaEnabled.value) {
      //     refreshCaptcha()
      //   }
      // })
    }
  })
}

// 注册处理
const handleRegister = () => {
  proxy.$refs.registerRef.validate(valid => {
    if (valid) {
      registerLoading.value = true

      // 模拟注册API调用
      setTimeout(() => {
        ElMessageBox.alert(
          `<div style="color: #67C23A;">恭喜您，邮箱 ${registerForm.value.email} 注册成功！</div>`,
          '注册成功',
          {
            dangerouslyUseHTMLString: true,
            type: 'success',
          }
        ).then(() => {
          activeTab.value = 'login'
          resetRegisterForm()
        })
        registerLoading.value = false
      }, 1000)

      // 实际API调用代码
      // const registerData = {
      //   email: registerForm.value.email,
      //   emailCode: registerForm.value.emailCode,
      //   password: registerForm.value.password
      // }
      //
      // register(registerData).then(() => {
      //   // 处理注册成功逻辑
      // }).catch(() => {
      //   registerLoading.value = false
      // })
    }
  })
}

// 发送邮箱验证码
const sendEmailCode = () => {
  if (!registerForm.value.email) {
    ElMessage.warning('请先输入邮箱地址')
    return
  }

  // 模拟发送验证码
  ElMessage.success('验证码已发送到您的邮箱')
  startEmailCodeCountdown()

  // 实际API调用代码
  // sendEmailVerificationCode(registerForm.value.email).then(() => {
  //   ElMessage.success('验证码已发送到您的邮箱')
  //   startEmailCodeCountdown()
  // }).catch(() => {
  //   ElMessage.error('验证码发送失败，请重试')
  // })
}

// 发送忘记密码邮箱验证码
const sendForgotEmailCode = () => {
  if (!forgotPasswordForm.value.email) {
    ElMessage.warning('请先输入邮箱地址')
    return
  }

  // 模拟发送验证码
  ElMessage.success('验证码已发送到您的邮箱')
  startForgotEmailCodeCountdown()
}

// 邮箱验证码倒计时
const startEmailCodeCountdown = () => {
  emailCodeDisabled.value = true
  emailCodeCountdown.value = 60

  const timer = setInterval(() => {
    emailCodeCountdown.value--
    emailCodeText.value = `${emailCodeCountdown.value}s后重新获取`

    if (emailCodeCountdown.value <= 0) {
      clearInterval(timer)
      emailCodeDisabled.value = false
      emailCodeText.value = '获取验证码'
    }
  }, 1000)
}

// 忘记密码邮箱验证码倒计时
const startForgotEmailCodeCountdown = () => {
  forgotEmailCodeDisabled.value = true
  forgotEmailCodeCountdown.value = 60

  const timer = setInterval(() => {
    forgotEmailCodeCountdown.value--
    forgotEmailCodeText.value = `${forgotEmailCodeCountdown.value}s后重新获取`

    if (forgotEmailCodeCountdown.value <= 0) {
      clearInterval(timer)
      forgotEmailCodeDisabled.value = false
      forgotEmailCodeText.value = '获取验证码'
    }
  }, 1000)
}

// 显示忘记密码对话框
const showForgotPassword = () => {
  forgotPasswordVisible.value = true
  resetForgotPasswordForm()
}

// 重置密码处理
const handleResetPassword = () => {
  proxy.$refs.forgotPasswordRef.validate(valid => {
    if (valid) {
      resetPasswordLoading.value = true

      // 模拟重置密码API调用
      setTimeout(() => {
        ElMessage.success('密码重置成功，请使用新密码登录')
        forgotPasswordVisible.value = false
        resetForgotPasswordForm()
        resetPasswordLoading.value = false
      }, 1000)

      // 实际API调用代码
      // const resetData = {
      //   email: forgotPasswordForm.value.email,
      //   emailCode: forgotPasswordForm.value.emailCode,
      //   newPassword: forgotPasswordForm.value.newPassword
      // }
      //
      // resetPassword(resetData).then(() => {
      //   ElMessage.success('密码重置成功，请使用新密码登录')
      //   forgotPasswordVisible.value = false
      //   resetForgotPasswordForm()
      //   resetPasswordLoading.value = false
      // }).catch(() => {
      //   resetPasswordLoading.value = false
      // })
    }
  })
}

// 刷新验证码
const refreshCaptcha = () => {
  getCodeImg().then(res => {
    captchaEnabled.value = res.captchaEnabled === undefined ? true : res.captchaEnabled
    if (captchaEnabled.value) {
      captchaUrl.value = "data:image/gif;base64," + res.img
      loginForm.value.uuid = res.uuid
    }
  })
}

// 重置表单
const resetLoginForm = () => {
  loginForm.value = {
    email: '',
    password: '',
    captcha: '',
    rememberMe: false,
    uuid: ''
  }
  if (proxy.$refs.loginRef) {
    proxy.$refs.loginRef.resetFields()
  }
}

const resetRegisterForm = () => {
  registerForm.value = {
    email: '',
    emailCode: '',
    password: '',
    confirmPassword: ''
  }
  if (proxy.$refs.registerRef) {
    proxy.$refs.registerRef.resetFields()
  }
  // 重置验证码状态
  emailCodeDisabled.value = false
  emailCodeText.value = '获取验证码'
}

const resetForgotPasswordForm = () => {
  forgotPasswordForm.value = {
    email: '',
    emailCode: '',
    newPassword: '',
    confirmNewPassword: ''
  }
  if (proxy.$refs.forgotPasswordRef) {
    proxy.$refs.forgotPasswordRef.resetFields()
  }
  // 重置验证码状态
  forgotEmailCodeDisabled.value = false
  forgotEmailCodeText.value = '获取验证码'
}

// 获取Cookie中保存的登录信息
const getCookie = () => {
  const email = Cookies.get("email")
  const password = Cookies.get("password")
  const rememberMe = Cookies.get("rememberMe")

  if (email && password && rememberMe) {
    loginForm.value.email = email
    loginForm.value.password = decrypt(password)
    loginForm.value.rememberMe = Boolean(rememberMe)
  }
}

// 初始化
const init = () => {
  refreshCaptcha()
  getCookie()
}

init()
</script>

<style lang='scss' scoped>
.login-container {
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  min-height: 90vh;
  padding: 20px;
}

.login-wrapper {
  width: 100%;
  max-width: 400px;
}

.login-card {
  border-radius: 6px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
  overflow: hidden;

  :deep(.el-card__body) {
    padding: 30px 25px 25px;
  }
}

.login-tabs {
  :deep(.el-tabs__header) {
    margin: 0 0 25px 0;
  }

  :deep(.el-tabs__nav-wrap::after) {
    display: none;
  }

  :deep(.el-tabs__nav) {
    width: 100%;
    display: flex;
  }

  :deep(.el-tabs__item) {
    font-size: 15px;
    font-weight: 500;
    padding: 0 20px;
    flex: 1;
    text-align: center;
    justify-content: center;
  }

  :deep(.el-tabs__active-bar) {
    background-color: #409eff;
  }
}

.login-form,
.register-form {
  .el-form-item {
    margin-bottom: 20px;

    :deep(.el-input__wrapper) {
      border-radius: 4px;
      box-shadow: 0 0 0 1px #dcdfe6 inset;
      transition: all 0.3s;

      &:hover {
        box-shadow: 0 0 0 1px #c0c4cc inset;
      }

      &.is-focus {
        box-shadow: 0 0 0 1px #409eff inset;
      }
    }

    :deep(.el-input__inner) {
      height: 40px;
      line-height: 40px;
      font-size: 14px;
    }

    :deep(.el-input__prefix) {
      display: flex;
      align-items: center;
      justify-content: center;
      width: 35px;
    }
  }
}

.captcha-container {
  display: flex;
  gap: 10px;
  align-items: flex-start;

  .captcha-input {
    flex: 1;
  }

  .captcha-image {
    width: 110px;
    height: 40px;
    border: 1px solid #dcdfe6;
    border-radius: 4px;
    cursor: pointer;
    position: relative;
    overflow: hidden;
    transition: border-color 0.3s;

    &:hover {
      border-color: #409eff;

      .refresh-tip {
        opacity: 1;
      }
    }

    img {
      width: 100%;
      height: 100%;
      object-fit: cover;
    }

    .refresh-tip {
      position: absolute;
      top: 0;
      left: 0;
      right: 0;
      bottom: 0;
      background: rgba(0, 0, 0, 0.6);
      color: white;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 11px;
      opacity: 0;
      transition: opacity 0.3s;
    }
  }
}

.email-code-container {
  display: flex;
  gap: 10px;

  .email-code-input {
    flex: 1;
  }

  .send-code-btn {
    width: 110px;
    height: 40px;
    border-radius: 4px;
  }
}

.login-options {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;

  .el-checkbox {
    :deep(.el-checkbox__label) {
      font-size: 13px;
      color: #606266;
    }
  }

  .el-link {
    font-size: 13px;
  }
}

.login-button,
.register-button {
  width: 100%;
  height: 40px;
  border-radius: 4px;
  font-size: 15px;
  font-weight: 500;
  background: linear-gradient(135deg, #409eff 0%, #5a9cff 100%);
  border: none;
  transition: all 0.3s;

  &:hover {
    background: linear-gradient(135deg, #337ecc 0%, #4a8cff 100%);
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(64, 158, 255, 0.3);
  }

  &:active {
    transform: translateY(0);
  }
}

.card-footer {
  text-align: center;
  margin-top: 15px;
  padding-top: 15px;
  border-top: 1px solid #f0f0f0;
  color: #909399;
  font-size: 13px;

  .el-link {
    margin-left: 6px;
    font-size: 13px;
  }
}

.footer {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  height: 50px;
  line-height: 50px;
  text-align: center;
  color: rgba(255, 255, 255, 0.8);
  font-size: 12px;
  background: rgba(0, 0, 0, 0.1);
  backdrop-filter: blur(10px);
}

// 对话框样式
:deep(.el-dialog) {
  border-radius: 6px;

  .el-dialog__header {
    padding: 18px 18px 8px;
    border-bottom: 1px solid #f0f0f0;

    .el-dialog__title {
      font-size: 16px;
      font-weight: 600;
      color: #303133;
    }
  }

  .el-dialog__body {
    padding: 18px;
  }

  .el-dialog__footer {
    padding: 8px 18px 18px;
    border-top: 1px solid #f0f0f0;
  }
}

// 响应式设计
@media (max-width: 768px) {
  .login-container {
    padding: 10px;
  }

  .login-card {
    :deep(.el-card__body) {
      padding: 25px 18px 18px;
    }
  }

  .captcha-container {
    flex-direction: column;

    .captcha-image {
      width: 100%;
      height: 50px;
    }
  }

  .email-code-container {
    flex-direction: column;

    .send-code-btn {
      width: 100%;
    }
  }

  .login-options {
    flex-direction: column;
    gap: 12px;
    align-items: flex-start;
  }
}

// 动画效果
.login-card {
  animation: slideInUp 0.6s ease-out;
}

@keyframes slideInUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

// 加载状态
.el-button.is-loading {
  pointer-events: none;
}
</style>
