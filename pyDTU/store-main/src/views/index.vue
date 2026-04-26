<template>
  <div class="repository-overview">
    <!-- 页面标题和操作栏 -->
    <div class="page-header">
      <div class="header-left">
        <h1 class="page-title">我的仓库</h1>
      </div>
      <div class="header-right">
        <el-input
          v-model="searchQuery"
          placeholder="搜索仓库..."
          size="default"
          class="search-input"
          clearable
          @input="handleSearch"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        <el-button type="primary" size="default" @click="showCreateDialog">
          <el-icon><Plus /></el-icon>
          新建仓库
        </el-button>
      </div>
    </div>

    <!-- 仓库列表 -->
    <div class="repository-list" v-loading="loading">
      <div v-if="filteredRepositories.length === 0 && !loading" class="empty-state">
        <el-empty description="暂无仓库">
          <el-button type="primary" @click="showCreateDialog">创建第一个仓库</el-button>
        </el-empty>
      </div>

      <div v-else class="repository-grid">
        <el-card
          v-for="repo in filteredRepositories"
          :key="repo.id"
          class="repository-card"
          shadow="hover"
        >
          <div class="card-header">
            <div class="repo-info">
              <div class="repo-name-row">
                <h3 class="repo-name" @click="viewRepository(repo)">{{ repo.name }}</h3>
                <el-tag
                  :type="repo.isPrivate ? 'warning' : 'success'"
                  size="small"
                  class="visibility-tag"
                >
                  {{ repo.isPrivate ? '私有' : '公开' }}
                </el-tag>
              </div>
              <p class="repo-description">{{ repo.description || '暂无描述' }}</p>
            </div>
          </div>

          <div class="card-footer">
            <div class="repo-meta">
              <span class="update-time">
                <el-icon><Clock /></el-icon>
                {{ formatTime(repo.updatedAt) }}
              </span>
              <span class="repo-size" v-if="repo.size">
                <el-icon><Document /></el-icon>
                {{ formatSize(repo.size) }}
              </span>
            </div>

            <div class="repo-actions">
              <el-tooltip content="下载仓库" placement="top">
                <el-button
                  type="primary"
                  size="small"
                  circle
                  @click="downloadRepository(repo)"
                >
                  <el-icon><Download /></el-icon>
                </el-button>
              </el-tooltip>

              <el-tooltip content="编辑仓库" placement="top">
                <el-button
                  type="info"
                  size="small"
                  circle
                  @click="editRepository(repo)"
                >
                  <el-icon><Edit /></el-icon>
                </el-button>
              </el-tooltip>

              <el-tooltip content="删除仓库" placement="top">
                <el-button
                  type="danger"
                  size="small"
                  circle
                  @click="confirmDelete(repo)"
                >
                  <el-icon><Delete /></el-icon>
                </el-button>
              </el-tooltip>
            </div>
          </div>
        </el-card>
      </div>
    </div>

    <!-- 新建仓库对话框 -->
    <el-dialog
      v-model="createDialogVisible"
      title="新建仓库"
      width="500px"
      :close-on-click-modal="false"
    >
      <el-form
        ref="createFormRef"
        :model="createForm"
        :rules="createRules"
        label-width="80px"
      >
        <el-form-item label="仓库名称" prop="name">
          <el-input
            v-model="createForm.name"
            placeholder="请输入仓库名称"
            maxlength="50"
            show-word-limit
          />
        </el-form-item>

        <el-form-item label="描述" prop="description">
          <el-input
            v-model="createForm.description"
            type="textarea"
            placeholder="请输入仓库描述（可选）"
            :rows="3"
            maxlength="200"
            show-word-limit
          />
        </el-form-item>

        <el-form-item label="可见性" prop="isPrivate">
          <el-radio-group v-model="createForm.isPrivate">
            <el-radio :label="false">
              <el-icon><Unlock /></el-icon>
              公开 - 任何人都可以查看
            </el-radio>
            <el-radio :label="true">
              <el-icon><Lock /></el-icon>
              私有 - 只有您可以查看
            </el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>

      <template #footer>
        <span class="dialog-footer">
          <el-button @click="createDialogVisible = false">取消</el-button>
          <el-button type="primary" :loading="createLoading" @click="handleCreate">
            创建仓库
          </el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 编辑仓库对话框 -->
    <el-dialog
      v-model="editDialogVisible"
      title="编辑仓库"
      width="500px"
      :close-on-click-modal="false"
    >
      <el-form
        ref="editFormRef"
        :model="editForm"
        :rules="createRules"
        label-width="80px"
      >
        <el-form-item label="仓库名称" prop="name">
          <el-input
            v-model="editForm.name"
            placeholder="请输入仓库名称"
            maxlength="50"
            show-word-limit
          />
        </el-form-item>

        <el-form-item label="描述" prop="description">
          <el-input
            v-model="editForm.description"
            type="textarea"
            placeholder="请输入仓库描述（可选）"
            :rows="3"
            maxlength="200"
            show-word-limit
          />
        </el-form-item>

        <el-form-item label="可见性" prop="isPrivate">
          <el-radio-group v-model="editForm.isPrivate">
            <el-radio :label="false">
              <el-icon><Unlock /></el-icon>
              公开 - 任何人都可以查看
            </el-radio>
            <el-radio :label="true">
              <el-icon><Lock /></el-icon>
              私有 - 只有您可以查看
            </el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>

      <template #footer>
        <span class="dialog-footer">
          <el-button @click="editDialogVisible = false">取消</el-button>
          <el-button type="primary" :loading="editLoading" @click="handleEdit">
            保存更改
          </el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup name="Index">
import { ref, reactive, computed, onMounted, getCurrentInstance } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Search,
  Plus,
  Clock,
  Document,
  Download,
  Edit,
  Delete,
  Lock,
  Unlock
} from '@element-plus/icons-vue'

const { proxy } = getCurrentInstance()
const router = useRouter()

// 响应式数据
const loading = ref(false)
const searchQuery = ref('')
const createDialogVisible = ref(false)
const editDialogVisible = ref(false)
const createLoading = ref(false)
const editLoading = ref(false)
const currentEditRepo = ref(null)

// 仓库列表数据
const repositories = ref([
  {
    id: 1,
    name: 'my-vue-project',
    description: '一个基于 Vue 3 的现代化前端项目，包含完整的用户管理和权限系统',
    isPrivate: false,
    updatedAt: new Date('2024-01-15T10:30:00'),
    size: 2048576, // 2MB
    createdAt: new Date('2024-01-01T09:00:00')
  },
  {
    id: 2,
    name: 'api-server',
    description: 'Node.js RESTful API 服务器，提供用户认证和数据管理功能',
    isPrivate: true,
    updatedAt: new Date('2024-01-14T16:45:00'),
    size: 5242880, // 5MB
    createdAt: new Date('2023-12-20T14:20:00')
  },
  {
    id: 3,
    name: 'mobile-app',
    description: '跨平台移动应用，支持 iOS 和 Android',
    isPrivate: false,
    updatedAt: new Date('2024-01-13T08:15:00'),
    size: 10485760, // 10MB
    createdAt: new Date('2023-11-15T11:30:00')
  },
  {
    id: 4,
    name: 'data-analysis',
    description: '数据分析工具集，包含数据清洗、可视化和机器学习模块',
    isPrivate: true,
    updatedAt: new Date('2024-01-12T13:20:00'),
    size: 15728640, // 15MB
    createdAt: new Date('2023-10-01T16:45:00')
  },
  {
    id: 5,
    name: 'documentation',
    description: '项目文档和技术规范',
    isPrivate: false,
    updatedAt: new Date('2024-01-11T09:30:00'),
    size: 1048576, // 1MB
    createdAt: new Date('2023-09-10T10:15:00')
  },
  {
    id: 6,
    name: 'microservice-demo',
    description: '',
    isPrivate: true,
    updatedAt: new Date('2024-01-10T14:50:00'),
    size: 8388608, // 8MB
    createdAt: new Date('2023-08-25T12:00:00')
  }
])

// 新建仓库表单
const createForm = reactive({
  name: '',
  description: '',
  isPrivate: false
})

// 编辑仓库表单
const editForm = reactive({
  name: '',
  description: '',
  isPrivate: false
})

// 表单验证规则
const createRules = {
  name: [
    { required: true, message: '请输入仓库名称', trigger: 'blur' },
    { min: 2, max: 50, message: '仓库名称长度在 2 到 50 个字符', trigger: 'blur' },
    { pattern: /^[a-zA-Z0-9_-]+$/, message: '仓库名称只能包含字母、数字、下划线和连字符', trigger: 'blur' }
  ]
}

// 计算属性 - 过滤后的仓库列表
const filteredRepositories = computed(() => {
  if (!searchQuery.value) {
    return repositories.value
  }

  const query = searchQuery.value.toLowerCase()
  return repositories.value.filter(repo =>
    repo.name.toLowerCase().includes(query) ||
    (repo.description && repo.description.toLowerCase().includes(query))
  )
})

// 方法
const handleSearch = () => {
  // 搜索逻辑已通过计算属性实现
}

const showCreateDialog = () => {
  resetCreateForm()
  createDialogVisible.value = true
}

const resetCreateForm = () => {
  createForm.name = ''
  createForm.description = ''
  createForm.isPrivate = false
  if (proxy.$refs.createFormRef) {
    proxy.$refs.createFormRef.resetFields()
  }
}

const handleCreate = () => {
  proxy.$refs.createFormRef.validate((valid) => {
    if (valid) {
      createLoading.value = true

      // 模拟API调用
      setTimeout(() => {
        const newRepo = {
          id: Date.now(),
          name: createForm.name,
          description: createForm.description,
          isPrivate: createForm.isPrivate,
          updatedAt: new Date(),
          createdAt: new Date(),
          size: 0
        }

        repositories.value.unshift(newRepo)
        createDialogVisible.value = false
        createLoading.value = false
        ElMessage.success('仓库创建成功')
        resetCreateForm()
      }, 1000)
    }
  })
}

const editRepository = (repo) => {
  currentEditRepo.value = repo
  editForm.name = repo.name
  editForm.description = repo.description
  editForm.isPrivate = repo.isPrivate
  editDialogVisible.value = true
}

const handleEdit = () => {
  proxy.$refs.editFormRef.validate((valid) => {
    if (valid) {
      editLoading.value = true

      // 模拟API调用
      setTimeout(() => {
        const repo = currentEditRepo.value
        repo.name = editForm.name
        repo.description = editForm.description
        repo.isPrivate = editForm.isPrivate
        repo.updatedAt = new Date()

        editDialogVisible.value = false
        editLoading.value = false
        ElMessage.success('仓库更新成功')
      }, 1000)
    }
  })
}

const viewRepository = (repo) => {
  // 跳转到项目列表页面
  router.push({
    name: 'list-item',
    params: { id: repo.id },
    query: { name: repo.name }
  })
}

const downloadRepository = (repo) => {
  ElMessage.info(`正在下载仓库: ${repo.name}`)

  // 模拟下载过程
  setTimeout(() => {
    ElMessage.success(`仓库 ${repo.name} 下载完成`)
  }, 2000)

  // 实际下载逻辑
  // const link = document.createElement('a')
  // link.href = `/api/repositories/${repo.id}/download`
  // link.download = `${repo.name}.zip`
  // link.click()
}

const confirmDelete = (repo) => {
  ElMessageBox.confirm(
    `确定要删除仓库 "${repo.name}" 吗？此操作不可撤销。`,
    '删除确认',
    {
      confirmButtonText: '确定删除',
      cancelButtonText: '取消',
      type: 'warning',
      confirmButtonClass: 'el-button--danger'
    }
  ).then(() => {
    deleteRepository(repo)
  }).catch(() => {
    ElMessage.info('已取消删除')
  })
}

const deleteRepository = (repo) => {
  loading.value = true

  // 模拟API调用
  setTimeout(() => {
    const index = repositories.value.findIndex(r => r.id === repo.id)
    if (index > -1) {
      repositories.value.splice(index, 1)
    }
    loading.value = false
    ElMessage.success(`仓库 ${repo.name} 已删除`)
  }, 1000)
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

const formatSize = (bytes) => {
  if (bytes === 0) return '0 B'

  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))

  return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i]
}

// 生命周期
onMounted(() => {
  // 可以在这里加载仓库数据
  // loadRepositories()
})
</script>

<style scoped lang="scss">
.repository-overview {
  padding: 20px;
  background-color: #f5f7fa;
  min-height: 100vh;
}

// 页面头部
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;

  .header-left {
    .page-title {
      margin: 0;
      font-size: 24px;
      font-weight: 600;
      color: #303133;
    }
  }

  .header-right {
    display: flex;
    align-items: center;
    gap: 12px;

    .search-input {
      width: 250px;

      :deep(.el-input__wrapper) {
        border-radius: 6px;
        height: 32px;
      }

      :deep(.el-input__inner) {
        height: 32px;
        line-height: 32px;
        font-size: 13px;
      }
    }

    .el-button {
      border-radius: 6px;
      font-weight: 500;
      height: 32px;
      padding: 0 12px;
      font-size: 13px;
    }
  }
}

// 仓库列表
.repository-list {
  .empty-state {
    text-align: center;
    padding: 60px 20px;
    background: white;
    border-radius: 8px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  }

  .repository-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
  }
}

// 仓库卡片
.repository-card {
  border-radius: 6px;
  border: 1px solid #e4e7ed;
  transition: all 0.3s ease;

  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
  }

  :deep(.el-card__body) {
    padding: 16px;
  }

  .card-header {
    margin-bottom: 12px;

    .repo-info {
      .repo-name-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 6px;

        .repo-name {
          margin: 0;
          font-size: 16px;
          font-weight: 600;
          color: #303133;
          cursor: pointer;

          &:hover {
            color: #409eff;
          }
        }

        .visibility-tag {
          font-size: 11px;
        }
      }

      .repo-description {
        margin: 0;
        color: #606266;
        font-size: 13px;
        line-height: 1.4;
        display: -webkit-box;
        -webkit-line-clamp: 2;
        -webkit-box-orient: vertical;
        overflow: hidden;
        min-height: 36px;
      }
    }
  }

  .card-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-top: 12px;
    border-top: 1px solid #f0f2f5;

    .repo-meta {
      display: flex;
      flex-direction: column;
      gap: 4px;
      align-items: flex-start;

      .update-time,
      .repo-size {
        display: flex;
        align-items: center;
        gap: 4px;
        color: #909399;
        font-size: 11px;

        .el-icon {
          font-size: 12px;
        }
      }
    }

    .repo-actions {
      display: flex;
      gap: 6px;

      .el-button {
        width: 28px;
        height: 28px;

        .el-icon {
          font-size: 12px;
        }
      }
    }
  }
}

// 对话框样式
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

// 表单样式
.el-form {
  .el-form-item {
    margin-bottom: 20px;

    :deep(.el-input__wrapper) {
      border-radius: 6px;
    }

    :deep(.el-textarea__inner) {
      border-radius: 6px;
    }
  }

  .el-radio-group {
    .el-radio {
      display: flex;
      align-items: center;
      margin-bottom: 12px;
      padding: 12px;
      border: 1px solid #e4e7ed;
      border-radius: 6px;
      transition: all 0.3s;

      &:hover {
        border-color: #409eff;
        background-color: #f0f9ff;
      }

      &.is-checked {
        border-color: #409eff;
        background-color: #f0f9ff;
      }

      :deep(.el-radio__label) {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 14px;
        color: #606266;
      }
    }
  }
}

// 响应式设计
@media (max-width: 1200px) {
  .repository-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .repository-overview {
    padding: 16px;
  }

  .page-header {
    flex-direction: column;
    gap: 16px;
    align-items: stretch;

    .header-left {
      text-align: center;
    }

    .header-right {
      flex-direction: column;
      gap: 12px;

      .search-input {
        width: 100%;
      }
    }
  }

  .repository-grid {
    grid-template-columns: 1fr;
    gap: 12px;
  }

  .repository-card {
    .card-footer {
      .repo-meta {
        flex-direction: row;
        gap: 12px;
      }

      .repo-actions {
        gap: 4px;
      }
    }
  }
}

// 加载动画
.repository-list {
  position: relative;

  &.el-loading-parent--relative {
    .el-loading-mask {
      border-radius: 8px;
    }
  }
}

// 动画效果
.repository-card {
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

