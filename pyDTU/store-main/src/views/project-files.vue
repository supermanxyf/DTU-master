<template>
  <div class="project-files">
    <!-- 页面头部 -->
    <div class="page-header">
      <div class="header-left">
        <el-button type="text" @click="goBack" class="back-button">
          <el-icon><ArrowLeft /></el-icon>
          返回项目列表
        </el-button>
        <div class="breadcrumb">
          <span class="repository-name">{{ repositoryName }}</span>
          <el-icon><ArrowRight /></el-icon>
          <span class="project-name">{{ projectName }}</span>
        </div>
      </div>
    </div>

    <!-- 主要内容区域 -->
    <div class="content-wrapper">
      <!-- 左侧文件列表 -->
      <div class="file-sidebar">
        <div class="sidebar-header">
          <h3>项目文件</h3>
        </div>
        <div class="file-list">
          <div 
            v-for="file in projectFiles" 
            :key="file.name"
            :class="['file-item', { active: currentFile?.name === file.name }]"
            @click="selectFile(file)"
          >
            <div class="file-info">
              <el-icon class="file-icon">
                <Document v-if="file.type === 'md'" />
                <Folder v-else />
              </el-icon>
              <div class="file-details">
                <div class="file-name">{{ file.name }}</div>
                <div class="file-meta">
                  <span class="file-size">{{ formatSize(file.size) }}</span>
                  <span class="file-time">{{ formatTime(file.updatedAt) }}</span>
                </div>
              </div>
            </div>
            <div class="file-actions" v-if="file.type === 'zip'">
              <el-tooltip content="下载文件" placement="top">
                <el-button 
                  type="primary" 
                  size="small" 
                  circle 
                  @click.stop="downloadFile(file)"
                >
                  <el-icon><Download /></el-icon>
                </el-button>
              </el-tooltip>
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧内容区域 -->
      <div class="content-area">
        <!-- 项目简介 -->
        <div v-if="!currentFile" class="project-overview">
          <div class="overview-header">
            <h2>{{ projectName }}</h2>
            <div class="project-meta">
              <el-tag :type="getStatusType(projectData.status)" size="large">
                {{ projectData.status }}
              </el-tag>
              <span class="version">v{{ projectData.version }}</span>
            </div>
          </div>
          
          <div class="overview-content">
            <div class="description-section">
              <h3>项目描述</h3>
              <p>{{ projectData.description }}</p>
            </div>
            
            <div class="tech-section">
              <h3>技术栈</h3>
              <div class="tech-tags">
                <el-tag
                  v-for="tech in projectData.technologies"
                  :key="tech"
                  type="info"
                  class="tech-tag"
                >
                  {{ tech }}
                </el-tag>
              </div>
            </div>
          </div>
        </div>

        <!-- 文件内容查看/编辑 -->
        <div v-else-if="currentFile.type === 'md'" class="file-viewer">
          <div class="viewer-header">
            <div class="file-title">
              <el-icon><Document /></el-icon>
              <span>{{ currentFile.name }}</span>
            </div>
            <div class="viewer-actions">
              <el-button-group>
                <el-button
                  :type="viewMode === 'preview' ? 'primary' : 'default'"
                  @click="viewMode = 'preview'"
                >
                  <el-icon><View /></el-icon>
                  预览
                </el-button>
                <el-button
                  :type="viewMode === 'edit' ? 'primary' : 'default'"
                  @click="viewMode = 'edit'"
                >
                  <el-icon><Edit /></el-icon>
                  编辑
                </el-button>
              </el-button-group>

              <el-button type="success" @click="saveFile" :loading="saving">
                <el-icon><Check /></el-icon>
                保存
              </el-button>
            </div>
          </div>

          <div class="viewer-content">
            <!-- 预览模式 -->
            <div v-if="viewMode === 'preview'" class="preview-only">
              <div class="markdown-content" v-html="renderedMarkdown"></div>
            </div>

            <!-- 编辑模式 -->
            <div v-else class="edit-only">
              <el-input
                v-model="fileContent"
                type="textarea"
                :rows="30"
                placeholder="请输入 Markdown 内容..."
                class="markdown-editor"
              />
            </div>
          </div>
        </div>

        <!-- ZIP 文件显示 -->
        <div v-else-if="currentFile.type === 'zip'" class="zip-viewer">
          <div class="zip-info">
            <div class="zip-icon">
              <el-icon size="64"><Folder /></el-icon>
            </div>
            <h3>{{ currentFile.name }}</h3>
            <p>这是一个压缩文件，无法在线预览</p>
            <div class="zip-meta">
              <div class="meta-item">
                <span class="label">文件大小:</span>
                <span class="value">{{ formatSize(currentFile.size) }}</span>
              </div>
              <div class="meta-item">
                <span class="label">更新时间:</span>
                <span class="value">{{ formatTime(currentFile.updatedAt) }}</span>
              </div>
            </div>
            <el-button type="primary" size="large" @click="downloadFile(currentFile)">
              <el-icon><Download /></el-icon>
              下载文件
            </el-button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup name="ProjectFiles">
import { ref, reactive, computed, onMounted, getCurrentInstance, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  ArrowLeft,
  ArrowRight,
  Document,
  Folder,
  Download,
  View,
  Edit,
  Check
} from '@element-plus/icons-vue'

const { proxy } = getCurrentInstance()
const route = useRoute()
const router = useRouter()

// 响应式数据
const repositoryName = ref('')
const projectName = ref('')
const currentFile = ref(null)
const fileContent = ref('')
const viewMode = ref('preview') // preview, edit
const saving = ref(false)

// 项目数据
const projectData = ref({
  id: 1,
  name: '',
  description: '',
  status: '开发中',
  version: '1.0.0',
  technologies: [],
  updatedAt: new Date()
})

// 项目文件列表
const projectFiles = ref([
  {
    name: 'project-v1.0.0.zip',
    type: 'zip',
    size: 2048576,
    updatedAt: new Date('2024-01-15T10:30:00')
  },
  {
    name: 'README.md',
    type: 'md',
    size: 4096,
    updatedAt: new Date('2024-01-15T09:15:00')
  }
])

// 计算属性

const renderedMarkdown = computed(() => {
  if (!fileContent.value) return ''

  // 简单的 Markdown 渲染
  return fileContent.value
    .replace(/^# (.*$)/gim, '<h1>$1</h1>')
    .replace(/^## (.*$)/gim, '<h2>$1</h2>')
    .replace(/^### (.*$)/gim, '<h3>$1</h3>')
    .replace(/^#### (.*$)/gim, '<h4>$1</h4>')
    .replace(/\*\*(.*?)\*\*/gim, '<strong>$1</strong>')
    .replace(/\*(.*?)\*/gim, '<em>$1</em>')
    .replace(/```(\w+)?\n([\s\S]*?)```/gim, '<pre><code class="language-$1">$2</code></pre>')
    .replace(/`([^`]+)`/gim, '<code>$1</code>')
    .replace(/^\- (.*$)/gim, '<li>$1</li>')
    .replace(/^(\d+)\. (.*$)/gim, '<li>$1. $2</li>')
    .replace(/(<li>.*<\/li>)/s, '<ul>$1</ul>')
    .replace(/\[([^\]]+)\]\(([^)]+)\)/gim, '<a href="$2" target="_blank">$1</a>')
    .replace(/\n\n/gim, '</p><p>')
    .replace(/\n/gim, '<br>')
    .replace(/^(.*)$/gim, '<p>$1</p>')
    .replace(/<p><h/gim, '<h')
    .replace(/<\/h([1-6])><\/p>/gim, '</h$1>')
    .replace(/<p><ul>/gim, '<ul>')
    .replace(/<\/ul><\/p>/gim, '</ul>')
    .replace(/<p><pre>/gim, '<pre>')
    .replace(/<\/pre><\/p>/gim, '</pre>')
})

// 方法
const goBack = () => {
  router.back()
}

const getStatusType = (status) => {
  const statusMap = {
    '开发中': 'primary',
    '测试中': 'warning',
    '已完成': 'success',
    '已暂停': 'info'
  }
  return statusMap[status] || 'info'
}

const selectFile = (file) => {
  if (file.type === 'md') {
    currentFile.value = file
    loadFileContent(file)
  } else if (file.type === 'zip') {
    currentFile.value = file
  }
}

const loadFileContent = (file) => {
  // 模拟加载文件内容
  const content = `# ${projectName.value}

## 项目简介

${projectData.value.description}

## 技术栈

${projectData.value.technologies?.map(tech => `- ${tech}`).join('\n')}

## 版本信息

当前版本: v${projectData.value.version}
状态: ${projectData.value.status}

## 快速开始

### 安装依赖

\`\`\`bash
npm install
\`\`\`

### 启动项目

\`\`\`bash
npm run dev
\`\`\`

### 构建项目

\`\`\`bash
npm run build
\`\`\`

## 项目结构

\`\`\`
src/
├── components/     # 组件目录
├── views/         # 页面目录
├── utils/         # 工具函数
├── assets/        # 静态资源
└── main.js        # 入口文件
\`\`\`

## 开发指南

### 代码规范

- 使用 ESLint 进行代码检查
- 遵循 Vue 3 Composition API 规范
- 组件命名使用 PascalCase

### 提交规范

- feat: 新功能
- fix: 修复问题
- docs: 文档更新
- style: 代码格式调整
- refactor: 代码重构

## 贡献指南

1. Fork 本仓库
2. 创建特性分支: \`git checkout -b feature/new-feature\`
3. 提交更改: \`git commit -am 'Add new feature'\`
4. 推送分支: \`git push origin feature/new-feature\`
5. 创建 Pull Request

## 许可证

MIT License

## 联系方式

如有问题，请联系开发团队。`

  fileContent.value = content
}

const downloadFile = (file) => {
  ElMessage.info(`正在下载文件: ${file.name}`)

  // 模拟下载过程
  setTimeout(() => {
    ElMessage.success(`文件 ${file.name} 下载完成`)
  }, 1500)

  // 实际下载逻辑
  // const link = document.createElement('a')
  // link.href = `/api/files/${file.id}/download`
  // link.download = file.name
  // link.click()
}

const saveFile = () => {
  if (!currentFile.value || currentFile.value.type !== 'md') {
    ElMessage.warning('只能保存 Markdown 文件')
    return
  }

  saving.value = true

  // 模拟保存过程
  setTimeout(() => {
    ElMessage.success(`文件 ${currentFile.value.name} 保存成功`)
    saving.value = false

    // 更新文件的修改时间
    currentFile.value.updatedAt = new Date()
  }, 1000)

  // 实际保存逻辑
  // const saveData = {
  //   fileName: currentFile.value.name,
  //   content: fileContent.value
  // }
  // saveFileContent(saveData)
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

// 监听文件内容变化，实时更新预览
watch(fileContent, () => {
  // 可以在这里添加自动保存逻辑
}, { deep: true })

// 生命周期
onMounted(() => {
  // 获取路由参数
  repositoryName.value = route.query.repositoryName || '仓库'
  projectName.value = route.query.projectName || '项目'

  // 模拟加载项目数据
  loadProjectData()
})

const loadProjectData = () => {
  // 模拟根据项目ID加载项目数据
  const projectId = route.params.projectId

  // 这里应该根据实际的项目ID从API获取数据
  projectData.value = {
    id: projectId,
    name: projectName.value,
    description: '这是一个示例项目，展示了如何使用现代化的前端技术栈构建用户界面。项目包含了完整的开发工具链和最佳实践。',
    status: '开发中',
    version: '1.2.0',
    technologies: ['Vue.js', 'Element Plus', 'Vite', 'SCSS', 'JavaScript'],
    updatedAt: new Date('2024-01-15T10:30:00')
  }

  // 更新文件列表中的项目名称
  projectFiles.value[0].name = `${projectName.value}-v${projectData.value.version}.zip`
}
</script>

<style scoped lang="scss">
.project-files {
  height: 100vh;
  background-color: #f5f7fa;
  display: flex;
  flex-direction: column;
}

// 页面头部
.page-header {
  background: white;
  padding: 16px 20px;
  border-bottom: 1px solid #e4e7ed;

  .header-left {
    display: flex;
    align-items: center;
    gap: 16px;

    .back-button {
      padding: 8px 12px;
      font-size: 14px;

      .el-icon {
        margin-right: 4px;
      }
    }

    .breadcrumb {
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 16px;

      .repository-name {
        color: #909399;
      }

      .project-name {
        color: #303133;
        font-weight: 600;
      }

      .el-icon {
        color: #c0c4cc;
        font-size: 14px;
      }
    }
  }
}

// 主要内容区域
.content-wrapper {
  flex: 1;
  display: flex;
  overflow: hidden;
}

// 左侧文件列表
.file-sidebar {
  width: 300px;
  background: white;
  border-right: 1px solid #e4e7ed;
  display: flex;
  flex-direction: column;

  .sidebar-header {
    padding: 16px 20px;
    border-bottom: 1px solid #f0f2f5;

    h3 {
      margin: 0;
      font-size: 16px;
      font-weight: 600;
      color: #303133;
    }
  }

  .file-list {
    flex: 1;
    overflow-y: auto;

    .file-item {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 12px 20px;
      cursor: pointer;
      border-bottom: 1px solid #f0f2f5;
      transition: all 0.3s;

      &:hover {
        background-color: #f5f7fa;
      }

      &.active {
        background-color: #e6f7ff;
        border-right: 3px solid #409eff;
      }

      .file-info {
        display: flex;
        align-items: center;
        gap: 12px;
        flex: 1;

        .file-icon {
          font-size: 20px;
          color: #409eff;
        }

        .file-details {
          flex: 1;

          .file-name {
            font-size: 14px;
            font-weight: 500;
            color: #303133;
            margin-bottom: 4px;
          }

          .file-meta {
            display: flex;
            gap: 12px;
            font-size: 12px;
            color: #909399;
          }
        }
      }

      .file-actions {
        opacity: 0;
        transition: opacity 0.3s;
      }

      &:hover .file-actions {
        opacity: 1;
      }
    }
  }
}

// 右侧内容区域
.content-area {
  flex: 1;
  background: white;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

// 项目概览
.project-overview {
  padding: 24px;
  overflow-y: auto;

  .overview-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 24px;
    padding-bottom: 16px;
    border-bottom: 1px solid #f0f2f5;

    h2 {
      margin: 0;
      font-size: 24px;
      font-weight: 600;
      color: #303133;
    }

    .project-meta {
      display: flex;
      align-items: center;
      gap: 12px;

      .version {
        font-size: 14px;
        color: #606266;
        background: #f0f2f5;
        padding: 4px 8px;
        border-radius: 4px;
      }
    }
  }

  .overview-content {
    .description-section,
    .tech-section,
    .stats-section {
      margin-bottom: 24px;

      h3 {
        margin: 0 0 12px 0;
        font-size: 16px;
        font-weight: 600;
        color: #303133;
      }

      p {
        margin: 0;
        line-height: 1.6;
        color: #606266;
      }
    }

    .tech-tags {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;

      .tech-tag {
        font-size: 12px;
      }
    }


  }
}

// 文件查看器
.file-viewer {
  display: flex;
  flex-direction: column;
  height: 100%;

  .viewer-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 16px 20px;
    border-bottom: 1px solid #f0f2f5;
    background: #fafbfc;

    .file-title {
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 16px;
      font-weight: 600;
      color: #303133;

      .el-icon {
        color: #409eff;
      }
    }

    .viewer-actions {
      display: flex;
      gap: 12px;
    }
  }

  .viewer-content {
    flex: 1;
    overflow: hidden;

    .preview-only,
    .edit-only {
      height: 100%;
      padding: 20px;
      overflow-y: auto;
    }


  }
}

// Markdown 内容样式
.markdown-content {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif;
  font-size: 14px;
  line-height: 1.6;
  color: #24292e;

  h1, h2, h3, h4, h5, h6 {
    margin-top: 24px;
    margin-bottom: 16px;
    font-weight: 600;
    line-height: 1.25;
    color: #1f2328;

    &:first-child {
      margin-top: 0;
    }
  }

  h1 {
    font-size: 2em;
    border-bottom: 1px solid #d0d7de;
    padding-bottom: 0.3em;
  }

  h2 {
    font-size: 1.5em;
    border-bottom: 1px solid #d0d7de;
    padding-bottom: 0.3em;
  }

  h3 {
    font-size: 1.25em;
  }

  h4 {
    font-size: 1em;
  }

  p {
    margin-bottom: 16px;

    &:last-child {
      margin-bottom: 0;
    }
  }

  code {
    padding: 0.2em 0.4em;
    margin: 0;
    font-size: 85%;
    background-color: #f6f8fa;
    border-radius: 6px;
    font-family: ui-monospace, SFMono-Regular, 'SF Mono', Consolas, 'Liberation Mono', Menlo, monospace;
  }

  pre {
    padding: 16px;
    overflow: auto;
    font-size: 85%;
    line-height: 1.45;
    background-color: #f6f8fa;
    border-radius: 6px;
    margin-bottom: 16px;

    code {
      padding: 0;
      margin: 0;
      background-color: transparent;
      border-radius: 0;
      font-size: 100%;
    }
  }

  ul, ol {
    padding-left: 2em;
    margin-bottom: 16px;

    li {
      margin-bottom: 0.25em;
    }
  }

  table {
    border-spacing: 0;
    border-collapse: collapse;
    margin-bottom: 16px;
    width: 100%;

    th, td {
      padding: 6px 13px;
      border: 1px solid #d0d7de;
    }

    th {
      background-color: #f6f8fa;
      font-weight: 600;
    }

    tr:nth-child(2n) {
      background-color: #f6f8fa;
    }
  }

  blockquote {
    padding: 0 1em;
    color: #656d76;
    border-left: 0.25em solid #d0d7de;
    margin-bottom: 16px;

    > :first-child {
      margin-top: 0;
    }

    > :last-child {
      margin-bottom: 0;
    }
  }

  a {
    color: #0969da;
    text-decoration: none;

    &:hover {
      text-decoration: underline;
    }
  }

  strong {
    font-weight: 600;
  }

  em {
    font-style: italic;
  }
}

// ZIP 文件查看器
.zip-viewer {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;

  .zip-info {
    text-align: center;
    max-width: 400px;

    .zip-icon {
      margin-bottom: 16px;
      color: #f39c12;
    }

    h3 {
      margin: 0 0 8px 0;
      font-size: 18px;
      color: #303133;
    }

    p {
      margin: 0 0 24px 0;
      color: #606266;
    }

    .zip-meta {
      margin-bottom: 24px;

      .meta-item {
        display: flex;
        justify-content: space-between;
        margin-bottom: 8px;

        .label {
          color: #909399;
        }

        .value {
          color: #303133;
          font-weight: 500;
        }
      }
    }
  }
}

// 响应式设计
@media (max-width: 768px) {
  .content-wrapper {
    flex-direction: column;
  }

  .file-sidebar {
    width: 100%;
    height: 200px;
    border-right: none;
    border-bottom: 1px solid #e4e7ed;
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

// 编辑器样式优化
.markdown-editor {
  :deep(.el-textarea__inner) {
    font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', 'Consolas', 'Liberation Mono', monospace;
    font-size: 14px;
    line-height: 1.6;
    tab-size: 2;

    &:focus {
      box-shadow: none;
      border-color: #409eff;
    }
  }
}
</style>
