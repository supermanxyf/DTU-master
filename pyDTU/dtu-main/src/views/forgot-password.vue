<template>
  <div class="login">
    <el-card>
      <el-form ref="forgotFormRef" :model="forgotForm" :rules="forgotRules" class="login-form">
        <h3 class="title">{{ title }}</h3>
        <h4 class="subtitle">忘记密码</h4>
        
        <el-form-item prop="username">
          <el-input
            v-model="forgotForm.username"
            type="text"
            size="large"
            auto-complete="off"
            placeholder="账号"
            @keyup.enter="handleForgot"
          >
            <template #prefix><svg-icon icon-class="user" class="el-input__icon input-icon" /></template>
          </el-input>
        </el-form-item>
        
        <el-form-item prop="email">
          <el-input
            v-model="forgotForm.email"
            type="email"
            size="large"
            auto-complete="off"
            placeholder="电子邮箱"
            @keyup.enter="handleForgot"
          >
            <template #prefix><svg-icon icon-class="email" class="el-input__icon input-icon" /></template>
          </el-input>
        </el-form-item>
        
        <el-form-item prop="code" v-if="captchaEnabled">
          <el-input
            v-model="forgotForm.code"
            size="large"
            auto-complete="off"
            placeholder="验证码"
            style="width: 63%"
            @keyup.enter="handleForgot"
          >
            <template #prefix><svg-icon icon-class="validCode" class="el-input__icon input-icon" /></template>
          </el-input>
          <div class="login-code">
            <div @click="getCode" class="login-code-text">{{ codeText }}</div>
          </div>
        </el-form-item>
        
        <el-form-item prop="password">
          <el-input
            v-model="forgotForm.password"
            type="password"
            size="large"
            auto-complete="off"
            placeholder="新密码"
            @keyup.enter="handleForgot"
          >
            <template #prefix><svg-icon icon-class="password" class="el-input__icon input-icon" /></template>
          </el-input>
        </el-form-item>
        
        <el-form-item prop="confirmPassword">
          <el-input
            v-model="forgotForm.confirmPassword"
            type="password"
            size="large"
            auto-complete="off"
            placeholder="确认新密码"
            @keyup.enter="handleForgot"
          >
            <template #prefix><svg-icon icon-class="password" class="el-input__icon input-icon" /></template>
          </el-input>
        </el-form-item>
        
        <el-form-item style="width:100%;">
          <el-button
            :loading="loading"
            size="large"
            type="primary"
            style="width:100%;"
            @click.prevent="handleForgot"
          >
            <span v-if="!loading">重置密码</span>
            <span v-else>重置中...</span>
          </el-button>
          <div style="float: right;">
            <router-link class="link-type" :to="'/login'">返回登录</router-link>
          </div>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getCodeImg, forgotPassword } from "@/api/login"
import { ElMessage, ElMessageBox } from 'element-plus'

const title = import.meta.env.VITE_APP_TITLE
const router = useRouter()
const forgotFormRef = ref(null)

const forgotForm = ref({
  username: "",
  email: "",
  code: "",
  uuid: "",
  password: "",
  confirmPassword: ""
})

const codeText = ref("")
const loading = ref(false)
const captchaEnabled = ref(true)

const equalToPassword = (rule, value, callback) => {
  if (forgotForm.value.password !== value) {
    callback(new Error("两次输入的密码不一致"))
  } else {
    callback()
  }
}

const forgotRules = {
  username: [
    { required: true, trigger: "blur", message: "请输入您的账号" },
    { min: 2, max: 20, message: "用户账号长度必须介于 2 和 20 之间", trigger: "blur" }
  ],
  email: [
    { required: true, trigger: "blur", message: "请输入您的电子邮箱" },
    { type: "email", trigger: "blur", message: "请输入正确的电子邮箱格式" }
  ],
  code: [{ required: true, trigger: "change", message: "请输入验证码" }],
  password: [
    { required: true, trigger: "blur", message: "请输入您的新密码" },
    { min: 5, max: 20, message: "用户密码长度必须介于 5 和 20 之间", trigger: "blur" },
    { pattern: /^[^<>'"|\\]+$/, message: "不能包含非法字符：< > \" ' \\ |", trigger: "blur" }
  ],
  confirmPassword: [
    { required: true, trigger: "blur", message: "请再次输入您的新密码" },
    { required: true, validator: equalToPassword, trigger: "blur" }
  ]
}

// 获取验证码
const getCode = () => {
  getCodeImg().then(res => {
    console.log('获取验证码响应:', res);
    console.log('res.img:', res.img);
    console.log('res.uuid:', res.uuid);
    // 直接使用响应数据
    captchaEnabled.value = res.captchaEnabled === undefined ? true : res.captchaEnabled
    if (captchaEnabled.value) {
      forgotForm.value.uuid = res.uuid
      codeText.value = res.img
      console.log('验证码数字:', codeText.value);
    }
  }).catch(error => {
    console.error('获取验证码失败:', error);
    console.error('错误详情:', error.message);
    console.error('错误堆栈:', error.stack);
    ElMessage.error('获取验证码失败');
  })
}

// 重置密码
const handleForgot = () => {
  forgotFormRef.value.validate((valid) => {
    if (valid) {
      loading.value = true
      const forgotData = {
        ...forgotForm.value
      }
      forgotPassword(forgotData).then(res => {
        ElMessageBox.alert("<font color='red'>密码重置成功！</font>", "系统提示", {
          dangerouslyUseHTMLString: true,
          type: "success",
        }).then(() => {
          router.push("/login")
        }).catch(() => {})
      }).catch(error => {
        loading.value = false
        // 显示错误信息
        const errorMessage = error.message || '密码重置失败'
        ElMessage({ message: errorMessage, type: 'error' })
        // 根据错误信息决定是否清空验证码
        if (errorMessage.includes('验证码错误')) {
          forgotForm.value.code = ''
        }
        if (captchaEnabled.value) {
          getCode()
        }
      })
    }
  })
}

// 初始化
onMounted(() => {
  getCode()
})
</script>

<style lang='scss' scoped>
.login {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100%;
  background-color: #f0f2f5;
  min-height: 100vh;
}

.title {
  margin: 0px auto 30px auto;
  text-align: center;
  color: #707070;
  font-size: 24px;
}

.subtitle {
  margin: 0px auto 30px auto;
  text-align: center;
  color: #707070;
  font-size: 16px;
}

.login-form {
  border-radius: 6px;
  background: #ffffff;
  width: 400px;
  padding: 25px 25px 5px 25px;
  z-index: 1;
  .el-input {
    height: 40px;
    input {
      height: 40px;
    }
  }
  .el-button {
    height: 40px;
    line-height: 40px;
  }
}

.input-icon {
  color: rgba(144, 147, 153, 0.6);
  font-size: 16px;
}

.login-code {
  width: 37%;
  height: 40px;
  float: right;
  text-align: center;
  line-height: 40px;
  cursor: pointer;
  user-select: none;
  font-size: 14px;
  color: #303133;
  border: 1px solid #DCDFE6;
  border-radius: 4px;
  background-color: #f5f7fa;
}

.login-code-text {
  width: 100%;
  height: 100%;
}

.link-type {
  color: #409EFF;
  text-decoration: none;
  font-size: 14px;
}

.link-type:hover {
  text-decoration: underline;
}

</style>