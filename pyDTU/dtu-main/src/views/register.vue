<template>
  <div class="register">
    <el-form ref="registerRef" :model="registerForm" :rules="registerRules" class="register-form">
      <h3 class="title">{{ title }}</h3>
      <el-form-item prop="username">
        <el-input 
          v-model="registerForm.username" 
          type="text" 
          size="large" 
          auto-complete="off" 
          placeholder="账号"
        >
          <template #prefix><svg-icon icon-class="user" class="el-input__icon input-icon" /></template>
        </el-input>
      </el-form-item>
      
      <el-form-item prop="real_name">
        <el-input
          v-model="registerForm.real_name"
          type="text"
          size="large" 
          auto-complete="off"
          placeholder="真实姓名"
          @keyup.enter="handleRegister"
        >
          <template #prefix><svg-icon icon-class="user" class="el-input__icon input-icon" /></template>
        </el-input>
      </el-form-item>
      
      <el-form-item prop="email">
        <el-input
          v-model="registerForm.email"
          type="email"
          size="large" 
          auto-complete="off"
          placeholder="电子邮箱"
          @keyup.enter="handleRegister"
        >
          <template #prefix><svg-icon icon-class="email" class="el-input__icon input-icon" /></template>
        </el-input>
      </el-form-item>
      
      <el-form-item prop="password">
        <el-input
          v-model="registerForm.password"
          type="password"
          size="large" 
          auto-complete="off"
          placeholder="密码"
          @keyup.enter="handleRegister"
        >
          <template #prefix><svg-icon icon-class="password" class="el-input__icon input-icon" /></template>
        </el-input>
      </el-form-item>
      <el-form-item prop="confirmPassword">
        <el-input
          v-model="registerForm.confirmPassword"
          type="password"
          size="large" 
          auto-complete="off"
          placeholder="确认密码"
          @keyup.enter="handleRegister"
        >
          <template #prefix><svg-icon icon-class="password" class="el-input__icon input-icon" /></template>
        </el-input>
      </el-form-item>
      <el-form-item prop="code" v-if="captchaEnabled">
        <el-input
          size="large" 
          v-model="registerForm.code"
          auto-complete="off"
          placeholder="验证码"
          style="width: 63%"
          @keyup.enter="handleRegister"
        >
          <template #prefix><svg-icon icon-class="validCode" class="el-input__icon input-icon" /></template>
        </el-input>
        <div class="register-code">
          <div @click="getCode" class="register-code-text">{{ codeText }}</div>
        </div>
      </el-form-item>
      <el-form-item prop="registerCode">
        <el-input
          v-model="registerForm.registerCode"
          type="text"
          size="large" 
          auto-complete="off"
          placeholder="注册码（选填，不填写默认为查看者）"
          @keyup.enter="handleRegister"
        >
          <template #prefix><svg-icon icon-class="lock" class="el-input__icon input-icon" /></template>
        </el-input>
      </el-form-item>
      <el-form-item style="width:100%;">
        <el-button
          :loading="loading"
          size="large" 
          type="primary"
          style="width:100%;"
          @click.prevent="handleRegister"
        >
          <span v-if="!loading">注 册</span>
          <span v-else>注 册 中...</span>
        </el-button>
        <div style="float: right;">
          <router-link class="link-type" :to="'/login'">使用已有账户登录</router-link>
        </div>
      </el-form-item>
    </el-form>
    <!--  底部  -->
  </div>
</template>

<script setup>
import { ElMessageBox, ElMessage } from "element-plus"
import { getCodeImg, register } from "@/api/login"
import { ref, getCurrentInstance } from "vue"
import { useRouter } from "vue-router"

const title = import.meta.env.VITE_APP_TITLE
const router = useRouter()
const { proxy } = getCurrentInstance()

const registerForm = ref({
  username: "",
  real_name: "",
  email: "",
  password: "",
  confirmPassword: "",
  code: "",
  uuid: "",
  registerCode: ""
})

const codeText = ref("")

const equalToPassword = (rule, value, callback) => {
  if (registerForm.value.password !== value) {
    callback(new Error("两次输入的密码不一致"))
  } else {
    callback()
  }
}

const registerRules = {
  username: [
    { required: true, trigger: "blur", message: "请输入您的账号" },
    { min: 2, max: 20, message: "用户账号长度必须介于 2 和 20 之间", trigger: "blur" }
  ],
  real_name: [
    { required: true, trigger: "blur", message: "请输入您的真实姓名" },
    { min: 2, max: 50, message: "真实姓名长度必须介于 2 和 50 之间", trigger: "blur" }
  ],
  email: [
    { required: true, trigger: "blur", message: "请输入您的电子邮箱" },
    { type: "email", trigger: "blur", message: "请输入正确的电子邮箱格式" }
  ],
  password: [
    { required: true, trigger: "blur", message: "请输入您的密码" },
    { min: 5, max: 20, message: "用户密码长度必须介于 5 和 20 之间", trigger: "blur" },
    { pattern: /^[^<>'"|\\]+$/, message: "不能包含非法字符：< > \" ' \\ |", trigger: "blur" }
  ],
  confirmPassword: [
    { required: true, trigger: "blur", message: "请再次输入您的密码" },
    { required: true, validator: equalToPassword, trigger: "blur" }
  ],
  code: [{ required: true, trigger: "change", message: "请输入验证码" }]
}

const loading = ref(false)
const captchaEnabled = ref(true)

function handleRegister() {
  proxy.$refs.registerRef.validate(valid => {
    if (valid) {
      loading.value = true
      // 准备注册数据
      const registerData = {
        ...registerForm.value,
        // 注册码验证，不填写默认为查看者
        registerCode: registerForm.value.registerCode || ''
      }
      register(registerData).then(res => {
        const username = registerForm.value.username
        ElMessageBox.alert("<font color='red'>恭喜你，您的账号 " + username + " 注册成功！</font>", "系统提示", {
          dangerouslyUseHTMLString: true,
          type: "success",
        }).then(() => {
          router.push("/login")
        }).catch(() => {})
      }).catch(error => {
        loading.value = false
        // 显示错误信息
        const errorMessage = error.message || '注册失败'
        
        // 检查是否是用户名重复错误
        if (errorMessage.includes('用户名已存在')) {
          // 显示确认框，点击确认后跳转到登录页面
          ElMessageBox.confirm('该账号已注册，无需再次注册', '系统提示', {
            confirmButtonText: '去登录',
            cancelButtonText: '取消',
            type: 'warning'
          }).then(() => {
            router.push("/login")
          }).catch(() => {
            // 取消操作，留在注册页面
          })
        } else {
          // 其他错误，显示普通错误提示
          ElMessage({ message: errorMessage, type: 'error' })
          // 根据错误信息决定是否清空验证码
          if (errorMessage.includes('验证码错误')) {
            registerForm.value.code = ''
          }
          if (captchaEnabled) {
            getCode()
          }
        }
      })
    }
  })
}

function getCode() {
  getCodeImg().then(res => {
    console.log('获取验证码响应:', res);
    console.log('res.img:', res.img);
    console.log('res.uuid:', res.uuid);
    // 直接使用响应数据
    captchaEnabled.value = res.captchaEnabled === undefined ? true : res.captchaEnabled;
    console.log('验证码启用状态:', captchaEnabled.value);
    if (captchaEnabled.value) {
      // 直接显示验证码数字
      codeText.value = res.img;
      registerForm.value.uuid = res.uuid;
      console.log('验证码数字:', codeText.value);
    }
  }).catch(error => {
    console.error('获取验证码失败:', error);
    console.error('错误详情:', error.message);
    console.error('错误堆栈:', error.stack);
    ElMessage.error('获取验证码失败');
  })
}

getCode()
</script>

<style lang='scss' scoped>
.register {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100%;
  background-image: url("../assets/images/login-background.jpg");
  background-size: cover;
}
.title {
  margin: 0px auto 30px auto;
  text-align: center;
  color: #707070;
}

.register-form {
  border-radius: 6px;
  background: #ffffff;
  width: 400px;
  padding: 25px 25px 5px 25px;
  .el-input {
    height: 40px;
    input {
      height: 40px;
    }
  }
  .input-icon {
    height: 39px;
    width: 14px;
    margin-left: 0px;
  }
}
.register-tip {
  font-size: 13px;
  text-align: center;
  color: #bfbfbf;
}
.register-code {
  width: 33%;
  height: 40px;
  float: right;
  img {
    cursor: pointer;
    vertical-align: middle;
  }
}
.register-code-text {
  height: 40px;
  line-height: 40px;
  text-align: center;
  background-color: #f5f7fa;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  font-weight: bold;
  letter-spacing: 2px;
  padding-left: 12px;
  color: #606266;
}
</style>
