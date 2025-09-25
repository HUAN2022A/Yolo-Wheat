<template>
  <div class="home">
    <!-- 英雄区域 -->
    <section class="hero">
      <div class="hero-content">
        <h2>小麦籽粒智能检测系统</h2>
        <p>利用YOLO目标检测与可视化特征，快速完成小麦籽粒检测与质量评估</p>
        <div class="hero-cta">
          <router-link to="/detection" class="btn-primary">开始检测</router-link>
          <router-link to="/history" class="btn-secondary">查看历史</router-link>
        </div>
        <div class="wheat-strip" aria-hidden="true"></div>
      </div>
    </section>

    <!-- 功能特点 -->
    <section class="features">
      <div class="container">
        <h3>系统功能</h3>
        <div class="feature-cards">
          <div class="feature-card">
            <div class="feature-icon">🌾</div>
            <h4>精准识别</h4>
            <p>基于深度学习模型的小麦籽粒识别技术，准确率高达98%以上</p>
          </div>
          <div class="feature-card">
            <div class="feature-icon">📈</div>
            <h4>数据分析</h4>
            <p>对检测结果进行智能分析，提供专业的质量评估报告</p>
          </div>
          <div class="feature-card">
            <div class="feature-icon">⚡</div>
            <h4>高效处理</h4>
            <p>批量处理能力，支持多张图片同时检测，提高工作效率</p>
          </div>
        </div>
      </div>
    </section>

    <!-- 使用流程 -->
    <section class="process">
      <div class="container">
        <h3>使用流程</h3>
        <div class="process-steps">
          <div class="step">
            <div class="step-number">1</div>
            <p>上传小麦籽粒图片</p>
          </div>
          <div class="step-arrow">→</div>
          <div class="step">
            <div class="step-number">2</div>
            <p>选择检测模式</p>
          </div>
          <div class="step-arrow">→</div>
          <div class="step">
            <div class="step-number">3</div>
            <p>可视化特征与结果生成</p>
          </div>
          <div class="step-arrow">→</div>
          <div class="step">
            <div class="step-number">4</div>
            <p>查看检测报告</p>
          </div>
        </div>
      </div>
    </section>

    <!-- 简易数据图表（SVG） -->
    <section class="charts">
      <div class="container">
        <h3>近期检测统计</h3>
        <div class="charts-grid">
          <div class="chart-card">
            <h4>样本量趋势</h4>
            <svg viewBox="0 0 300 120" class="chart">
              <polyline fill="none" stroke="#1a5fb4" stroke-width="3" points="0,100 40,90 80,70 120,85 160,60 200,50 240,40 280,35" />
              <line x1="0" y1="100" x2="300" y2="100" stroke="#ddd" />
              <line x1="0" y1="0" x2="0" y2="120" stroke="#ddd" />
            </svg>
          </div>
          <div class="chart-card">
            <h4>饱满率分布</h4>
            <svg viewBox="0 0 300 120" class="chart">
              <rect x="30" y="40" width="40" height="60" fill="#28a745" />
              <rect x="100" y="60" width="40" height="40" fill="#ffc107" />
              <rect x="170" y="75" width="40" height="25" fill="#dc3545" />
              <text x="35" y="30" font-size="10" fill="#666">高</text>
              <text x="105" y="30" font-size="10" fill="#666">中</text>
              <text x="175" y="30" font-size="10" fill="#666">低</text>
            </svg>
          </div>
        </div>
      </div>
    </section>

    <!-- 系统优势 -->

  </div>
</template>

<script setup lang="ts"></script>

<style scoped>
.home {
  background-color: #f8f9fa;
}

/* 英雄区域 */
.hero {
  background: linear-gradient(135deg, #1a5fb4 0%, #3a86ff 100%);
  color: white;
  padding: 5rem 0;
  text-align: center;
}

.hero-content h2 {
  font-size: 2.5rem;
  margin-bottom: 1rem;
  font-weight: 700;
}

.hero-content p {
  font-size: 1.2rem;
  margin-bottom: 2rem;
  max-width: 800px;
  margin-left: auto;
  margin-right: auto;
}

.hero-cta{display:flex;gap:12px;justify-content:center;align-items:center}
.btn-secondary{background-color:transparent;border:2px solid #fff;color:#fff;padding:1rem 2rem;border-radius:50px;font-weight:600;text-decoration:none;transition:all .3s}
.btn-secondary:hover{background-color:rgba(255,255,255,.15);transform:translateY(-2px);box-shadow:0 4px 15px rgba(0,0,0,.1)}
.wheat-strip{height:40px;margin-top:24px;background:repeating-linear-gradient(45deg,rgba(255,255,255,.2),rgba(255,255,255,.2) 10px,rgba(255,255,255,.1) 10px,rgba(255,255,255,.1) 20px);border-radius:8px}

.btn-primary {
  background-color: white;
  color: #1a5fb4;
  padding: 1rem 2rem;
  border-radius: 50px;
  font-size: 1.1rem;
  font-weight: 600;
  text-decoration: none;
  transition: all 0.3s ease;
  display: inline-block;
}

.btn-primary:hover {
  background-color: #f0f0f0;
  transform: translateY(-2px);
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
}

/* 功能特点 */
.features {
  padding: 4rem 0;
  background-color: white;
}

.features h3 {
  text-align: center;
  font-size: 2rem;
  margin-bottom: 3rem;
  color: #333;
}

.feature-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 2rem;
}

.feature-card {
  background-color: #f8f9fa;
  padding: 2rem;
  border-radius: 10px;
  text-align: center;
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.feature-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
}

.feature-icon {
  font-size: 3rem;
  margin-bottom: 1rem;
}

.feature-card h4 {
  font-size: 1.4rem;
  margin-bottom: 1rem;
  color: #1a5fb4;
}

.feature-card p {
  color: #666;
  line-height: 1.6;
}

/* 使用流程 */
.process {
  padding: 4rem 0;
  background-color: #f8f9fa;
}

.process h3 {
  text-align: center;
  font-size: 2rem;
  margin-bottom: 3rem;
  color: #333;
}

.process-steps {
  display: flex;
  justify-content: center;
  align-items: center;
  flex-wrap: wrap;
  gap: 1rem;
}

.step {
  background-color: white;
  padding: 1.5rem;
  border-radius: 10px;
  text-align: center;
  min-width: 150px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
}

.step-number {
  background-color: #1a5fb4;
  color: white;
  width: 30px;
  height: 30px;
  border-radius: 50%;
  display: flex;
  justify-content: center;
  align-items: center;
  margin: 0 auto 1rem;
  font-weight: bold;
}

.step-arrow {
  font-size: 1.5rem;
  color: #1a5fb4;
  display: none;
}

@media (min-width: 768px) {
  .step-arrow {
    display: block;
  }
}

/* 系统优势 */
.advantages {
  padding: 4rem 0;
  background-color: white;
}

.advantages h3 {
  text-align: center;
  font-size: 2rem;
  margin-bottom: 2rem;
  color: #333;
}

.advantage-list {
  max-width: 600px;
  margin: 0 auto;
  padding: 0;
  list-style: none;
}

.advantage-list li {
  padding: 1rem 0;
  font-size: 1.1rem;
  display: flex;
  align-items: center;
  border-bottom: 1px solid #e0e0e0;
}

.advantage-list li:last-child {
  border-bottom: none;
}

.check-icon {
  color: #28a745;
  margin-right: 1rem;
  font-size: 1.2rem;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .hero-content h2 {
    font-size: 2rem;
  }
  
  .hero-content p {
    font-size: 1rem;
  }
  
  .features h3,
  .process h3,
  .advantages h3 {
    font-size: 1.8rem;
  }
}

/* 图表区域 */
.charts{padding:4rem 0;background:#fff}
.charts h3{text-align:center;font-size:2rem;margin-bottom:2rem;color:#333}
.charts-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:1.5rem}
.chart-card{background:#f8f9fa;padding:1rem;border-radius:10px}
.chart{width:100%;height:auto}
</style>