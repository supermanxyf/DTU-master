<template>
  <div class="setting-container">
    <!-- 左侧标题 -->
    <div class="setting-header">
      <h1 class="setting-title">AppStore设置</h1>
    </div>

    <!-- 设置内容 -->
    <div class="setting-content">
      <!-- 账户安全卡片 -->
      <el-card class="setting-card" shadow="hover">
        <template #header>
          <div class="card-header">
            <el-icon class="header-icon"><Lock /></el-icon>
            <span class="header-title">账户安全</span>
          </div>
        </template>

        <!-- 修改密码表单 -->
        <el-form
          ref="passwordFormRef"
          :model="passwordForm"
          :rules="passwordRules"
          label-width="120px"
          class="password-form"
        >
          <el-form-item label="当前密码" prop="currentPassword">
            <el-input
              v-model="passwordForm.currentPassword"
              type="password"
              placeholder="请输入当前密码"
              show-password
              clearable
            />
          </el-form-item>

          <el-form-item label="新密码" prop="newPassword">
            <el-input
              v-model="passwordForm.newPassword"
              type="password"
              placeholder="请输入新密码"
              show-password
              clearable
            />
          </el-form-item>

          <el-form-item label="确认新密码" prop="confirmPassword">
            <el-input
              v-model="passwordForm.confirmPassword"
              type="password"
              placeholder="请再次输入新密码"
              show-password
              clearable
            />
          </el-form-item>

          <el-form-item>
            <el-button type="primary" @click="handlePasswordChange" :loading="passwordLoading">
              <el-icon><Check /></el-icon>
              更新密码
            </el-button>
            <el-button @click="resetPasswordForm">
              <el-icon><Refresh /></el-icon>
              重置
            </el-button>
          </el-form-item>
        </el-form>
      </el-card>

      <!-- 危险操作卡片 -->
      <el-card class="setting-card danger-card" shadow="hover">
        <template #header>
          <div class="card-header">
            <el-icon class="header-icon danger-icon"><Warning /></el-icon>
            <span class="header-title">危险操作</span>
          </div>
        </template>

        <div class="danger-section">
          <div class="danger-info">
            <h3>删除仓库</h3>
            <p>一旦删除仓库，将无法恢复。请谨慎操作。</p>
          </div>
          <el-button type="danger" @click="showDeleteDialog">
            <el-icon><Delete /></el-icon>
            删除仓库
          </el-button>
        </div>
      </el-card>
    </div>

    <!-- 删除仓库确认对话框 -->
    <el-dialog
      v-model="deleteDialogVisible"
      title="删除仓库"
      width="500px"
      :close-on-click-modal="false"
      :close-on-press-escape="false"
      class="delete-dialog"
    >
      <div class="delete-content">
        <div class="warning-section">
          <el-icon class="warning-icon"><WarningFilled /></el-icon>
          <div class="warning-text">
            <h3>确定要删除这个仓库吗？</h3>
            <p>此操作<strong>无法撤销</strong>。这将永久删除 <strong>{{ selectedRepository?.name }}</strong> 仓库及其所有内容。</p>
          </div>
        </div>

        <div class="confirmation-section">
          <p class="confirmation-text">
            请输入 <strong>{{ selectedRepository?.name }}</strong> 来确认删除：
          </p>
          <el-input
            v-model="confirmationInput"
            placeholder="输入仓库名称"
            class="confirmation-input"
            @input="validateConfirmation"
          />
          <div v-if="confirmationError" class="error-message">
            <el-icon><CircleCloseFilled /></el-icon>
            仓库名称不匹配
          </div>
        </div>

        <div class="consequences-section">
          <h4>删除此仓库将会：</h4>
          <ul class="consequences-list">
            <li>永久删除所有项目文件和代码</li>
            <li>删除所有项目历史记录</li>
            <li>移除所有相关的配置和设置</li>
            <li>无法恢复任何数据</li>
          </ul>
        </div>
      </div>

      <template #footer>
        <div class="dialog-footer">
          <el-button @click="cancelDelete">取消</el-button>
          <el-button
            type="danger"
            :disabled="!isConfirmationValid"
            :loading="deleteLoading"
            @click="confirmDelete"
          >
            <el-icon><Delete /></el-icon>
            我了解后果，删除此仓库
          </el-button>
        </div>
      </template>
    </el-dialog>

    <!-- 选择仓库对话框 -->
    <el-dialog
      v-model="selectRepoDialogVisible"
      title="选择要删除的仓库"
      width="600px"
      class="select-repo-dialog"
    >
      <div class="repo-list">
        <div
          v-for="repo in repositories"
          :key="repo.id"
          :class="['repo-item', { selected: selectedRepository?.id === repo.id }]"
          @click="selectRepository(repo)"
        >
          <div class="repo-info">
            <div class="repo-name">{{ repo.name }}</div>
            <div class="repo-description">{{ repo.description || '暂无描述' }}</div>
            <div class="repo-meta">
              <el-tag :type="repo.isPrivate ? 'warning' : 'success'" size="small">
                {{ repo.isPrivate ? '私有' : '公开' }}
              </el-tag>
              <span class="repo-time">{{ formatTime(repo.updatedAt) }}</span>
            </div>
          </div>
          <el-icon v-if="selectedRepository?.id === repo.id" class="selected-icon">
            <Check />
          </el-icon>
        </div>
      </div>

      <template #footer>
        <div class="dialog-footer">
          <el-button @click="selectRepoDialogVisible = false">取消</el-button>
          <el-button
            type="danger"
            :disabled="!selectedRepository"
            @click="proceedToDelete"
          >
            继续删除
          </el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup name="Setting">
import { ref, reactive, computed, getCurrentInstance } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Lock,
  Check,
  Refresh,
  Warning,
  Delete,
  WarningFilled,
  CircleCloseFilled
} from '@element-plus/icons-vue'

const { proxy } = getCurrentInstance()

// 响应式数据
const passwordLoading = ref(false)
const deleteDialogVisible = ref(false)
const selectRepoDialogVisible = ref(false)
const deleteLoading = ref(false)
const confirmationInput = ref('')
const confirmationError = ref(false)
const selectedRepository = ref(null)

// 密码表单
const passwordForm = reactive({
  currentPassword: '',
  newPassword: '',
  confirmPassword: ''
})

// 模拟仓库数据
const repositories = ref([
  {
    id: 1,
    name: 'my-vue-project',
    description: '一个基于 Vue 3 的现代化前端项目，包含完整的用户管理和权限系统',
    isPrivate: false,
    updatedAt: new Date('2024-01-15T10:30:00')
  },
  {
    id: 2,
    name: 'api-server',
    description: 'Node.js RESTful API 服务器，提供用户认证和数据管理功能',
    isPrivate: true,
    updatedAt: new Date('2024-01-14T16:45:00')
  },
  {
    id: 3,
    name: 'mobile-app',
    description: '跨平台移动应用，支持 iOS 和 Android',
    isPrivate: false,
    updatedAt: new Date('2024-01-13T08:15:00')
  },
  {
    id: 4,
    name: 'data-analysis',
    description: '数据分析工具集，包含数据清洗、可视化和机器学习模块',
    isPrivate: true,
    updatedAt: new Date('2024-01-12T13:20:00')
  }
])

// 表单验证规则
const passwordRules = {
  currentPassword: [
    { required: true, message: '请输入当前密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能少于6位', trigger: 'blur' }
  ],
  newPassword: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 8, message: '新密码长度不能少于8位', trigger: 'blur' },
    {
      pattern: /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]/,
      message: '密码必须包含大小写字母、数字和特殊字符',
      trigger: 'blur'
    }
  ],
  confirmPassword: [
    { required: true, message: '请确认新密码', trigger: 'blur' },
    {
      validator: (rule, value, callback) => {
        if (value !== passwordForm.newPassword) {
          callback(new Error('两次输入的密码不一致'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ]
}

// 计算属性
const isConfirmationValid = computed(() => {
  return confirmationInput.value === selectedRepository.value?.name && !confirmationError.value
})

// 方法
const handlePasswordChange = () => {
  proxy.$refs.passwordFormRef.validate((valid) => {
    if (valid) {
      passwordLoading.value = true

      // 模拟API调用
      setTimeout(() => {
        ElMessage.success('密码修改成功')
        passwordLoading.value = false
        resetPasswordForm()
      }, 2000)

      // 实际API调用
      // changePassword({
      //   currentPassword: passwordForm.currentPassword,
      //   newPassword: passwordForm.newPassword
      // }).then(() => {
      //   ElMessage.success('密码修改成功')
      //   passwordLoading.value = false
      //   resetPasswordForm()
      // }).catch(() => {
      //   passwordLoading.value = false
      // })
    }
  })
}

const resetPasswordForm = () => {
  Object.assign(passwordForm, {
    currentPassword: '',
    newPassword: '',
    confirmPassword: ''
  })
  if (proxy.$refs.passwordFormRef) {
    proxy.$refs.passwordFormRef.resetFields()
  }
}

const showDeleteDialog = () => {
  selectRepoDialogVisible.value = true
}

const selectRepository = (repo) => {
  selectedRepository.value = repo
}

const proceedToDelete = () => {
  if (!selectedRepository.value) {
    ElMessage.warning('请选择要删除的仓库')
    return
  }

  selectRepoDialogVisible.value = false
  deleteDialogVisible.value = true
  confirmationInput.value = ''
  confirmationError.value = false
}

const validateConfirmation = () => {
  confirmationError.value = confirmationInput.value !== '' &&
                           confirmationInput.value !== selectedRepository.value?.name
}

const cancelDelete = () => {
  deleteDialogVisible.value = false
  confirmationInput.value = ''
  confirmationError.value = false
  selectedRepository.value = null
}

const confirmDelete = () => {
  if (!isConfirmationValid.value) {
    ElMessage.error('请正确输入仓库名称')
    return
  }

  deleteLoading.value = true

  // 模拟删除API调用
  setTimeout(() => {
    const repoName = selectedRepository.value.name

    // 从列表中移除仓库
    const index = repositories.value.findIndex(repo => repo.id === selectedRepository.value.id)
    if (index > -1) {
      repositories.value.splice(index, 1)
    }

    ElMessage.success(`仓库 "${repoName}" 已成功删除`)
    deleteLoading.value = false
    deleteDialogVisible.value = false
    confirmationInput.value = ''
    selectedRepository.value = null
  }, 3000)

  // 实际API调用
  // deleteRepository(selectedRepository.value.id).then(() => {
  //   const repoName = selectedRepository.value.name
  //   ElMessage.success(`仓库 "${repoName}" 已成功删除`)
  //   deleteLoading.value = false
  //   deleteDialogVisible.value = false
  //   confirmationInput.value = ''
  //   selectedRepository.value = null
  //   // 刷新仓库列表
  //   loadRepositories()
  // }).catch(() => {
  //   deleteLoading.value = false
  // })
}

// 工具函数
const formatTime = (date) => {
  const now = new Date()
  const diff = now - date
  const days = Math.floor(diff / (1000 * 60 * 60 * 24))

  if (days === 0) {
    const hours = Math.floor(diff / (1000 * 60 * 60))
    if (hours === 0) {
      const minutes = Math.floor(diff / (1000 * 60))
      return minutes <= 0 ? '刚刚' : `${minutes} 分钟前`
    }
    return `${hours} 小时前`
  } else if (days === 1) {
    return '昨天'
  } else if (days < 7) {
    return `${days} 天前`
  } else {
    return date.toLocaleDateString('zh-CN')
  }
}
</script>

<style scoped lang="scss">
.setting-container {
  padding: 20px;
  background-color: #f5f7fa;
  min-height: 100vh;
}

// 页面标题
.setting-header {
  margin-bottom: 24px;

  .setting-title {
    margin: 0;
    font-size: 28px;
    font-weight: 600;
    color: #303133;
  }
}

// 设置内容
.setting-content {
  max-width: 800px;

  .setting-card {
    margin-bottom: 24px;
    border-radius: 8px;
    border: 1px solid #e4e7ed;

    &.danger-card {
      border-color: #f56c6c;

      :deep(.el-card__header) {
        background-color: #fef0f0;
        border-bottom-color: #fbc4c4;
      }
    }

    :deep(.el-card__header) {
      padding: 18px 20px;
      border-bottom: 1px solid #f0f2f5;

      .card-header {
        display: flex;
        align-items: center;
        gap: 8px;

        .header-icon {
          font-size: 18px;
          color: #409eff;

          &.danger-icon {
            color: #f56c6c;
          }
        }

        .header-title {
          font-size: 16px;
          font-weight: 600;
          color: #303133;
        }
      }
    }

    :deep(.el-card__body) {
      padding: 20px;
    }
  }
}

// 密码表单
.password-form {
  .el-form-item {
    margin-bottom: 20px;

    :deep(.el-input__wrapper) {
      border-radius: 6px;
    }

    :deep(.el-form-item__label) {
      font-weight: 500;
      color: #606266;
    }
  }

  .el-button {
    border-radius: 6px;

    + .el-button {
      margin-left: 12px;
    }
  }
}

// 危险操作区域
.danger-section {
  display: flex;
  justify-content: space-between;
  align-items: center;

  .danger-info {
    flex: 1;

    h3 {
      margin: 0 0 8px 0;
      font-size: 16px;
      font-weight: 600;
      color: #303133;
    }

    p {
      margin: 0;
      color: #606266;
      font-size: 14px;
      line-height: 1.5;
    }
  }

  .el-button {
    border-radius: 6px;
    margin-left: 20px;
  }
}

// 删除对话框
.delete-dialog {
  :deep(.el-dialog) {
    border-radius: 8px;

    .el-dialog__header {
      padding: 20px 20px 10px;
      border-bottom: 1px solid #f0f2f5;

      .el-dialog__title {
        font-size: 18px;
        font-weight: 600;
        color: #303133;
      }
    }

    .el-dialog__body {
      padding: 20px;
    }

    .el-dialog__footer {
      padding: 10px 20px 20px;
      border-top: 1px solid #f0f2f5;
    }
  }
}

.delete-content {
  .warning-section {
    display: flex;
    gap: 12px;
    margin-bottom: 24px;
    padding: 16px;
    background-color: #fef0f0;
    border: 1px solid #fbc4c4;
    border-radius: 6px;

    .warning-icon {
      font-size: 24px;
      color: #f56c6c;
      flex-shrink: 0;
      margin-top: 2px;
    }

    .warning-text {
      flex: 1;

      h3 {
        margin: 0 0 8px 0;
        font-size: 16px;
        font-weight: 600;
        color: #303133;
      }

      p {
        margin: 0;
        color: #606266;
        line-height: 1.5;

        strong {
          color: #f56c6c;
          font-weight: 600;
        }
      }
    }
  }

  .confirmation-section {
    margin-bottom: 24px;

    .confirmation-text {
      margin: 0 0 12px 0;
      color: #303133;
      font-weight: 500;

      strong {
        color: #f56c6c;
        font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
        background-color: #f8f9fa;
        padding: 2px 4px;
        border-radius: 3px;
      }
    }

    .confirmation-input {
      margin-bottom: 8px;

      :deep(.el-input__wrapper) {
        border-radius: 6px;
      }
    }

    .error-message {
      display: flex;
      align-items: center;
      gap: 6px;
      color: #f56c6c;
      font-size: 14px;

      .el-icon {
        font-size: 16px;
      }
    }
  }

  .consequences-section {
    h4 {
      margin: 0 0 12px 0;
      font-size: 14px;
      font-weight: 600;
      color: #303133;
    }

    .consequences-list {
      margin: 0;
      padding-left: 20px;
      color: #606266;

      li {
        margin-bottom: 6px;
        line-height: 1.4;

        &:last-child {
          margin-bottom: 0;
        }
      }
    }
  }
}

// 选择仓库对话框
.select-repo-dialog {
  :deep(.el-dialog) {
    border-radius: 8px;

    .el-dialog__header {
      padding: 20px 20px 10px;
      border-bottom: 1px solid #f0f2f5;

      .el-dialog__title {
        font-size: 18px;
        font-weight: 600;
        color: #303133;
      }
    }

    .el-dialog__body {
      padding: 20px;
      max-height: 400px;
      overflow-y: auto;
    }

    .el-dialog__footer {
      padding: 10px 20px 20px;
      border-top: 1px solid #f0f2f5;
    }
  }
}

.repo-list {
  .repo-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 16px;
    border: 1px solid #e4e7ed;
    border-radius: 6px;
    margin-bottom: 12px;
    cursor: pointer;
    transition: all 0.3s;

    &:hover {
      border-color: #409eff;
      background-color: #f0f9ff;
    }

    &.selected {
      border-color: #409eff;
      background-color: #e6f7ff;
    }

    &:last-child {
      margin-bottom: 0;
    }

    .repo-info {
      flex: 1;

      .repo-name {
        font-size: 16px;
        font-weight: 600;
        color: #303133;
        margin-bottom: 6px;
      }

      .repo-description {
        font-size: 14px;
        color: #606266;
        margin-bottom: 8px;
        line-height: 1.4;
      }

      .repo-meta {
        display: flex;
        align-items: center;
        gap: 12px;

        .repo-time {
          font-size: 12px;
          color: #909399;
        }
      }
    }

    .selected-icon {
      font-size: 20px;
      color: #409eff;
    }
  }
}

// 对话框底部
.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;

  .el-button {
    border-radius: 6px;
  }
}

// 响应式设计
@media (max-width: 768px) {
  .setting-container {
    padding: 16px;
  }

  .setting-content {
    max-width: 100%;
  }

  .danger-section {
    flex-direction: column;
    gap: 16px;
    align-items: stretch;

    .danger-info {
      text-align: center;
    }

    .el-button {
      margin-left: 0;
      width: 100%;
    }
  }

  .delete-content {
    .warning-section {
      flex-direction: column;
      text-align: center;

      .warning-icon {
        align-self: center;
        margin-top: 0;
      }
    }
  }

  .repo-list {
    .repo-item {
      flex-direction: column;
      align-items: stretch;

      .repo-info {
        margin-bottom: 12px;
      }

      .selected-icon {
        align-self: center;
      }
    }
  }
}

// 动画效果
.setting-card {
  animation: fadeInUp 0.6s ease-out;
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

// 滚动条样式
::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}

::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 3px;
}

::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 3px;

  &:hover {
    background: #a8a8a8;
  }
}
</style>