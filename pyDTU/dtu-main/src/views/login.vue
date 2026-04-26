<template>
  <div class="login">
   <el-card>
     <el-form ref="loginRef" :model="loginForm" :rules="loginRules" class="login-form">
       <h3 class="title">{{ title }}</h3>
       <el-form-item prop="username">
         <el-input
             v-model="loginForm.username"
             type="text"
             size="large"
             auto-complete="off"
             placeholder="账号"
         >
           <template #prefix><svg-icon icon-class="user" class="el-input__icon input-icon" /></template>
         </el-input>
       </el-form-item>
       <el-form-item prop="password">
         <el-input
             v-model="loginForm.password"
             type="password"
             size="large"
             auto-complete="off"
             placeholder="密码"
             @keyup.enter="handleLogin"
         >
           <template #prefix><svg-icon icon-class="password" class="el-input__icon input-icon" /></template>
         </el-input>
       </el-form-item>
       <el-form-item prop="code" v-if="captchaEnabled">
         <el-input
             v-model="loginForm.code"
             size="large"
             auto-complete="off"
             placeholder="验证码"
             style="width: 63%"
             @keyup.enter="handleLogin"
         >
           <template #prefix><svg-icon icon-class="validCode" class="el-input__icon input-icon" /></template>
         </el-input>
         <div class="login-code">
          <div @click="getCode" class="login-code-text">{{ codeText }}</div>
        </div>
       </el-form-item>
       <div style="display: flex; justify-content: space-between; align-items: center; margin: 0px 0px 25px 0px;">
         <el-checkbox v-model="loginForm.rememberMe">记住密码</el-checkbox>
         <router-link class="link-type" :to="'/forgot-password'">忘记密码</router-link>
       </div>
       <el-form-item style="width:100%;">
         <el-button
             :loading="loading"
             size="large"
             type="primary"
             style="width:100%;"
             @click.prevent="handleLogin"
         >
           <span v-if="!loading">登 录</span>
           <span v-else>登 录 中...</span>
         </el-button>
         <div style="float: right;" v-if="register">
           <router-link class="link-type" :to="'/register'">立即注册</router-link>
         </div>
       </el-form-item>
     </el-form>
   </el-card>
    <!--  底部  -->
    <div class="el-login-footer">
      <span>Copyright © 2018-2025 ruoyi.vip All Rights Reserved.</span>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { getCodeImg } from "@/api/login"
import Cookies from "js-cookie"
import { encrypt, decrypt } from "@/utils/jsencrypt"
import useUserStore from '@/store/modules/user'
import {constantRoutes} from "../router/index.js";
import {setToken} from "@/utils/auth.js";
import { ElMessage } from 'element-plus';

const title = import.meta.env.VITE_APP_TITLE
const userStore = useUserStore()
const route = useRoute()
const router = useRouter()
const loginRef = ref(null)

const loginForm = ref({
  username: "",
  password: "",
  rememberMe: false,
  code: "",
  uuid: ""
})

const loginRules = {
  username: [{ required: true, trigger: "blur", message: "请输入您的账号" }],
  password: [{ required: true, trigger: "blur", message: "请输入您的密码" }],
  code: [{ required: true, trigger: "change", message: "请输入验证码" }]
}

const codeUrl = ref("")
const codeText = ref("")
const loading = ref(false)
// 验证码开关
const captchaEnabled = ref(true)
// 注册开关
const register = ref(true)
const redirect = ref(undefined)

watch(route, (newRoute) => {
    redirect.value = newRoute.query && newRoute.query.redirect
}, { immediate: true })

function handleLogin() {
  loginRef.value.validate(valid => {
    if (valid) {
      loading.value = true
      // 勾选了需要记住密码设置在 cookie 中设置记住用户名和密码
      if (loginForm.value.rememberMe) {
        Cookies.set("username", loginForm.value.username, { expires: 30 })
        Cookies.set("password", encrypt(loginForm.value.password), { expires: 30 })
        Cookies.set("rememberMe", loginForm.value.rememberMe, { expires: 30 })
      } else {
        // 否则移除
        Cookies.remove("username")
        Cookies.remove("password")
        Cookies.remove("rememberMe")
      }
      // 调用action的登录方法
      userStore.login(loginForm.value).then(() => {
        const query = route.query
        const otherQueryParams = Object.keys(query).reduce((acc, cur) => {
          if (cur !== "redirect") {
            acc[cur] = query[cur]
          }
          return acc
        }, {})
        router.push({ path: redirect.value || "/", query: otherQueryParams })
      }).catch(error => {
        loading.value = false
        // 重新获取验证码
        if (captchaEnabled.value) {
          getCode()
        }
        // 获取错误信息
        const errorMessage = error.message || ''
        // 显示错误信息
        ElMessage({ message: errorMessage, type: 'error' })
        // 根据错误信息决定是否清空密码
        if (errorMessage.includes('用户名或密码错误')) {
          // 清空密码
          loginForm.value.password = ''
        } else if (errorMessage.includes('验证码错误')) {
          // 不清空账号和密码，只清空验证码
          loginForm.value.code = ''
        }
      })
    }
  })
}

function getCode() {
  console.log('开始获取验证码');
  // 使用request函数调用后端的captchaImage端点
  getCodeImg().then(res => {
    console.log('获取验证码响应:', res);
    console.log('res.img:', res.img);
    console.log('res.uuid:', res.uuid);
    // 直接使用响应数据
    captchaEnabled.value = res.captchaEnabled === undefined ? true : res.captchaEnabled
    console.log('验证码启用状态:', captchaEnabled.value);
    if (captchaEnabled.value) {
      // 直接显示验证码数字
      codeText.value = res.img;
      loginForm.value.uuid = res.uuid
      console.log('验证码数字:', codeText.value);
    }
  }).catch(error => {
    console.error('获取验证码失败:', error);
    console.error('错误详情:', error.message);
    console.error('错误堆栈:', error.stack);
    ElMessage.error('获取验证码失败');
  })
}

function getCookie() {
  const username = Cookies.get("username")
  const password = Cookies.get("password")
  const rememberMe = Cookies.get("rememberMe")
  if (rememberMe === "true") {
    loginForm.value = {
      username: username === undefined ? "" : username,
      password: password === undefined ? "" : decrypt(password),
      rememberMe: true
    }
  } else {
    loginForm.value = {
      username: "",
      password: "",
      rememberMe: false,
      code: "",
      uuid: ""
    }
  }
}

// 页面加载完成后调用getCode方法
onMounted(() => {
  getCode()
})
getCookie()

</script>

<style lang='scss' scoped>
.login {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100%;
  //background-image: url("../assets/images/login-background.jpg");
  background-size: cover;

}
.title {
  margin: 0px auto 30px auto;
  text-align: center;
  color: #707070;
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
  .input-icon {
    height: 39px;
    width: 14px;
    margin-left: 0px;
  }
}
.login-tip {
  font-size: 13px;
  text-align: center;
  color: #bfbfbf;
}
.login-code {
  width: 33%;
  height: 40px;
  float: right;
  img {
    cursor: pointer;
    vertical-align: middle;
  }
}
.el-login-footer {
  height: 40px;
  line-height: 40px;
  position: fixed;
  bottom: 0;
  width: 100%;
  text-align: center;
  color: #fff;
  font-family: Arial;
  font-size: 12px;
  letter-spacing: 1px;
}
.login-code-text {
  height: 40px;
  padding-left: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #f5f7fa;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  font-size: 18px;
  font-weight: bold;
  color: #303133;
  cursor: pointer;
  user-select: none;
  letter-spacing: 4px;
  text-transform: uppercase;
}

.login-code-text:hover {
  background-color: #ecf5ff;
  border-color: #c6e2ff;
}
</style>
