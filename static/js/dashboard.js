const DashboardApp = {
    data: {
        currentTime: new Date(),
        carbonStatus: null,
        weatherData: null,
        detectionData: null,
        recommendations: [],
        historicalData: [],
        dailyChallenge: null,
        cameraData: [],
    },
    
    config: {
        updateInterval: 5000,
        apiBaseUrl: '/api',
    },
    
    init: function() {
        this.initializeUI();
        this.startDataUpdates();
        this.hideLoading();
    },
    
    initializeUI: function() {
        this.updateTime();
        setInterval(() => this.updateTime(), 1000);
        this.initializeMockData();
    },
    
    hideLoading: function() {
        const loadingOverlay = document.getElementById('loading-overlay');
        if (loadingOverlay) {
            setTimeout(() => {
                loadingOverlay.classList.add('hidden');
            }, 1000);
        }
    },
    
    updateTime: function() {
        this.data.currentTime = new Date();
        const timeDisplay = document.querySelector('.time-display');
        if (timeDisplay) {
            const timeStr = this.data.currentTime.toLocaleString('zh-CN', {
                year: 'numeric',
                month: '2-digit',
                day: '2-digit',
                hour: '2-digit',
                minute: '2-digit',
                second: '2-digit',
            });
            timeDisplay.textContent = timeStr;
        }
    },
    
    initializeMockData: function() {
        this.data.cameraData = [
            { id: 'cam_001', name: '中心花园', x: 50, y: 40, vegetation_ratio: 0.75, person_count: 8, car_count: 2, tree_count: 15, grass_area: 180 },
            { id: 'cam_002', name: '社区入口', x: 75, y: 30, vegetation_ratio: 0.35, person_count: 15, car_count: 8, tree_count: 8, grass_area: 60 },
            { id: 'cam_003', name: '停车场', x: 25, y: 60, vegetation_ratio: 0.25, person_count: 5, car_count: 12, tree_count: 5, grass_area: 45 },
            { id: 'cam_004', name: '健身区', x: 60, y: 70, vegetation_ratio: 0.55, person_count: 12, car_count: 3, tree_count: 10, grass_area: 120 },
            { id: 'cam_005', name: '儿童游乐区', x: 40, y: 25, vegetation_ratio: 0.65, person_count: 18, car_count: 5, tree_count: 12, grass_area: 150 },
            { id: 'cam_006', name: '商业街', x: 80, y: 65, vegetation_ratio: 0.15, person_count: 25, car_count: 10, tree_count: 3, grass_area: 30 },
        ];
        
        this.data.historicalData = this.generateHistoricalData();
        
        this.updateCarbonStatus({ net: 5.2, absorption: 12.5, emission: 7.3 });
        
        this.data.weatherData = {
            temperature: 24.5,
            humidity: 58,
            wind_speed: 3.2,
            wind_direction: '东南风',
            condition: '多云',
            icon: '⛅',
            precipitation: 0,
            sunlight: 75,
            aqi: 65,
            aqi_level: '良',
        };
        
        this.data.detectionData = {
            summary: {
                person_count: 83,
                car_count: 40,
                bicycle_count: 18,
                motorcycle_count: 12,
                bus_count: 3,
                truck_count: 2,
                tree_count: 53,
                total_grass_area: 585,
            }
        };
        
        this.data.recommendations = [
            { id: 'rec_001', title: '选择公共交通出行', description: '当前车辆较多（40辆），绿色出行建议优先采用。', impact: 'high', priority: 'urgent', reduction_kg: 5.0, tags: ['交通'] },
            { id: 'rec_002', title: '节约用电', description: '当前天气适宜，注意关闭不使用的电器。', impact: 'medium', priority: 'important', reduction_kg: 1.5, tags: ['能源'] },
            { id: 'rec_003', title: '种植绿色植物', description: '当前天气适宜户外活动，正是参与绿化活动的好时机！', impact: 'low', priority: 'recommended', reduction_kg: 0.3, tags: ['绿化'] },
            { id: 'rec_004', title: '垃圾分类', description: '正确进行垃圾分类，可回收物再利用减少碳排放。', impact: 'medium', priority: 'recommended', reduction_kg: 0.8, tags: ['环保'] },
        ];
        
        this.data.dailyChallenge = {
            title: '无车日挑战',
            description: '今天选择公共交通、骑行或步行出行，完全不使用私家车。',
            difficulty: '中等',
            reward_points: 50,
            estimated_reduction: 5.0,
        };
        
        this.updateAllUI();
    },
    
    generateHistoricalData: function() {
        const data = [];
        const now = new Date();
        
        for (let i = 23; i >= 0; i--) {
            const hour = (now.getHours() - i + 24) % 24;
            let baseAbsorption = 8 + Math.random() * 6;
            let baseEmission = 6 + Math.random() * 8;
            
            if (hour >= 6 && hour <= 18) {
                baseAbsorption *= 1.5;
            } else {
                baseAbsorption *= 0.4;
            }
            
            if ((hour >= 7 && hour <= 9) || (hour >= 17 && hour <= 19)) {
                baseEmission *= 1.8;
            } else if (hour >= 22 || hour <= 5) {
                baseEmission *= 0.5;
            }
            
            data.push({
                hour: hour,
                absorption: parseFloat(baseAbsorption.toFixed(2)),
                emission: parseFloat(baseEmission.toFixed(2)),
                net: parseFloat((baseAbsorption - baseEmission).toFixed(2)),
            });
        }
        
        return data;
    },
    
    startDataUpdates: function() {
        setInterval(() => {
            this.updateRealTimeData();
        }, this.config.updateInterval);
    },
    
    updateRealTimeData: function() {
        this.data.cameraData.forEach(camera => {
            camera.vegetation_ratio = Math.max(0.1, Math.min(0.9, camera.vegetation_ratio + (Math.random() - 0.5) * 0.1));
            camera.person_count = Math.max(0, Math.min(30, camera.person_count + Math.floor((Math.random() - 0.5) * 4)));
            camera.car_count = Math.max(0, Math.min(15, camera.car_count + Math.floor((Math.random() - 0.5) * 2)));
        });
        
        const totalPersons = this.data.cameraData.reduce((sum, c) => sum + c.person_count, 0);
        const totalCars = this.data.cameraData.reduce((sum, c) => sum + c.car_count, 0);
        const avgVegetation = this.data.cameraData.reduce((sum, c) => sum + c.vegetation_ratio, 0) / this.data.cameraData.length;
        
        this.data.detectionData.summary.person_count = totalPersons;
        this.data.detectionData.summary.car_count = totalCars;
        
        const baseAbsorption = 10 + avgVegetation * 8;
        const baseEmission = 5 + totalCars * 0.3 + totalPersons * 0.05;
        
        this.updateCarbonStatus({
            net: parseFloat((baseAbsorption - baseEmission).toFixed(2)),
            absorption: parseFloat(baseAbsorption.toFixed(2)),
            emission: parseFloat(baseEmission.toFixed(2)),
        });
        
        this.updateCameraMarkers();
        this.updateStatsPanel();
    },
    
    updateCarbonStatus: function(data) {
        this.data.carbonStatus = data;
        this.updateStatusPanel();
    },
    
    updateStatusPanel: function() {
        const status = this.data.carbonStatus;
        if (!status) return;
        
        const statusPanel = document.querySelector('.status-panel');
        const statusValue = document.querySelector('.status-value');
        const statusLevel = document.querySelector('.status-level');
        
        if (statusPanel && statusValue && statusLevel) {
            const isPositive = status.net >= 0;
            
            statusPanel.className = `status-panel ${isPositive ? 'positive' : 'negative'}`;
            statusValue.className = `status-value ${isPositive ? 'positive' : 'negative'}`;
            statusValue.textContent = `${isPositive ? '+' : ''}${status.net} kg/h`;
            statusLevel.className = `status-level ${isPositive ? 'positive' : 'negative'}`;
            statusLevel.textContent = isPositive ? '碳汇状态' : '碳源状态';
            
            const absorptionEl = document.querySelector('.stat-card:nth-child(1) .stat-value');
            const emissionEl = document.querySelector('.stat-card:nth-child(2) .stat-value');
            
            if (absorptionEl) absorptionEl.textContent = status.absorption;
            if (emissionEl) emissionEl.textContent = status.emission;
        }
    },
    
    updateStatsPanel: function() {
        const detection = this.data.detectionData.summary;
        
        const personEl = document.querySelector('.stat-card:nth-child(3) .stat-value');
        const carEl = document.querySelector('.stat-card:nth-child(4) .stat-value');
        
        if (personEl) personEl.textContent = detection.person_count;
        if (carEl) carEl.textContent = detection.car_count;
    },
    
    updateCameraMarkers: function() {
        const markersContainer = document.querySelector('.camera-markers');
        if (!markersContainer) return;
        
        markersContainer.innerHTML = '';
        
        this.data.cameraData.forEach(camera => {
            const marker = document.createElement('div');
            marker.className = 'camera-marker';
            marker.style.left = `${camera.x}%`;
            marker.style.top = `${camera.y}%`;
            
            marker.innerHTML = `
                <div class="camera-dot"></div>
                <div class="camera-info">
                    <div class="camera-name">${camera.name}</div>
                    <div class="camera-detail">植被: ${(camera.vegetation_ratio * 100).toFixed(1)}%</div>
                    <div class="camera-detail">行人: ${camera.person_count} 人</div>
                    <div class="camera-detail">车辆: ${camera.car_count} 辆</div>
                </div>
            `;
            
            markersContainer.appendChild(marker);
        });
    },
    
    updateCharts: function() {
        this.updateEmissionChart();
        this.updateNetCarbonChart();
    },
    
    updateEmissionChart: function() {
        const chartContainer = document.querySelectorAll('.chart-container')[0];
        if (!chartContainer) return;
        
        const chartVisual = chartContainer.querySelector('.chart-visual');
        if (!chartVisual) return;
        
        chartVisual.innerHTML = '';
        
        const maxValue = Math.max(...this.data.historicalData.map(d => Math.max(d.absorption, d.emission)));
        
        this.data.historicalData.forEach((data, index) => {
            const absorptionHeight = (data.absorption / maxValue) * 100;
            const emissionHeight = (data.emission / maxValue) * 100;
            
            const barGroup = document.createElement('div');
            barGroup.style.cssText = `
                display: flex;
                flex: 1;
                align-items: flex-end;
                gap: 2px;
                position: relative;
            `;
            
            const absorptionBar = document.createElement('div');
            absorptionBar.className = 'chart-bar positive';
            absorptionBar.style.height = `${absorptionHeight}%`;
            absorptionBar.style.flex = '1';
            absorptionBar.innerHTML = `<div class="bar-tooltip">${data.hour}:00<br>吸收: ${data.absorption} kg</div>`;
            
            const emissionBar = document.createElement('div');
            emissionBar.className = 'chart-bar';
            emissionBar.style.height = `${emissionHeight}%`;
            emissionBar.style.flex = '1';
            emissionBar.style.background = 'linear-gradient(180deg, #ff6b6b 0%, rgba(255, 107, 107, 0.3) 100%)';
            emissionBar.innerHTML = `<div class="bar-tooltip">${data.hour}:00<br>排放: ${data.emission} kg</div>`;
            
            barGroup.appendChild(absorptionBar);
            barGroup.appendChild(emissionBar);
            chartVisual.appendChild(barGroup);
        });
    },
    
    updateNetCarbonChart: function() {
        const chartContainer = document.querySelectorAll('.chart-container')[1];
        if (!chartContainer) return;
        
        const chartVisual = chartContainer.querySelector('.chart-visual');
        if (!chartVisual) return;
        
        chartVisual.innerHTML = '';
        
        const maxAbsValue = Math.max(...this.data.historicalData.map(d => Math.abs(d.net)));
        const centerLine = 50;
        
        chartVisual.style.cssText = `
            height: 120px;
            display: flex;
            gap: 4px;
            padding: 0 5px;
            position: relative;
            align-items: center;
        `;
        
        this.data.historicalData.forEach((data) => {
            const percentage = (Math.abs(data.net) / maxAbsValue) * 50;
            const isPositive = data.net >= 0;
            
            const bar = document.createElement('div');
            bar.className = `chart-bar ${isPositive ? 'positive' : 'negative'}`;
            bar.style.cssText = `
                flex: 1;
                height: ${percentage}%;
                margin: ${isPositive ? '0 0 ' + (100 - percentage) + '% 0' : percentage + '% 0 0 0'};
                position: relative;
            `;
            bar.innerHTML = `<div class="bar-tooltip">${data.hour}:00<br>净碳汇: ${data.net >= 0 ? '+' : ''}${data.net} kg</div>`;
            
            chartVisual.appendChild(bar);
        });
    },
    
    updateWeatherPanel: function() {
        const weather = this.data.weatherData;
        if (!weather) return;
        
        const weatherIcon = document.querySelector('.weather-icon');
        const weatherTemp = document.querySelector('.weather-temp');
        const weatherDesc = document.querySelector('.weather-desc');
        
        if (weatherIcon) weatherIcon.textContent = weather.icon;
        if (weatherTemp) weatherTemp.textContent = `${weather.temperature}°C`;
        if (weatherDesc) weatherDesc.textContent = weather.condition;
        
        const weatherStats = document.querySelectorAll('.weather-stat');
        if (weatherStats.length >= 4) {
            const humidityStat = weatherStats[0].querySelector('.weather-stat-value');
            const windStat = weatherStats[1].querySelector('.weather-stat-value');
            const sunStat = weatherStats[2].querySelector('.weather-stat-value');
            const aqiStat = weatherStats[3].querySelector('.weather-stat-value');
            
            if (humidityStat) humidityStat.textContent = `${weather.humidity}%`;
            if (windStat) windStat.textContent = `${weather.wind_speed} m/s`;
            if (sunStat) sunStat.textContent = `${weather.sunlight}%`;
            if (aqiStat) aqiStat.textContent = `${weather.aqi} (${weather.aqi_level})`;
        }
    },
    
    updateRecommendations: function() {
        const container = document.querySelector('.recommendation-list');
        if (!container) return;
        
        container.innerHTML = '';
        
        this.data.recommendations.forEach(rec => {
            const item = document.createElement('div');
            item.className = `recommendation-item ${rec.priority}`;
            
            item.innerHTML = `
                <div class="recommendation-header">
                    <span class="recommendation-title">${rec.title}</span>
                    <span class="recommendation-tag ${rec.priority}">${this.getPriorityLabel(rec.priority)}</span>
                </div>
                <p class="recommendation-desc">${rec.description}</p>
                <div class="recommendation-impact">
                    <span class="reduction-value">预计减排: ${rec.reduction_kg} kg/天</span>
                    <span class="impact-level">影响: ${this.getImpactLabel(rec.impact)}</span>
                </div>
            `;
            
            container.appendChild(item);
        });
    },
    
    getPriorityLabel: function(priority) {
        const labels = {
            'urgent': '紧急',
            'important': '重要',
            'recommended': '推荐'
        };
        return labels[priority] || '推荐';
    },
    
    getImpactLabel: function(impact) {
        const labels = {
            'high': '高',
            'medium': '中',
            'low': '低'
        };
        return labels[impact] || '低';
    },
    
    updateDailyChallenge: function() {
        const challenge = this.data.dailyChallenge;
        if (!challenge) return;
        
        const challengeTitle = document.querySelector('.challenge-title');
        const challengeDesc = document.querySelector('.challenge-desc');
        const rewardPoints = document.querySelector('.reward-points');
        const difficulty = document.querySelector('.difficulty');
        
        if (challengeTitle) challengeTitle.textContent = `🏆 今日挑战: ${challenge.title}`;
        if (challengeDesc) challengeDesc.textContent = challenge.description;
        if (rewardPoints) rewardPoints.textContent = `奖励: ${challenge.reward_points} 积分`;
        if (difficulty) difficulty.textContent = `难度: ${challenge.difficulty}`;
    },
    
    updateAllUI: function() {
        this.updateStatusPanel();
        this.updateStatsPanel();
        this.updateCameraMarkers();
        this.updateCharts();
        this.updateWeatherPanel();
        this.updateRecommendations();
        this.updateDailyChallenge();
    },
    
    fetchData: async function(endpoint) {
        try {
            const response = await fetch(`${this.config.apiBaseUrl}${endpoint}`);
            if (response.ok) {
                return await response.json();
            }
        } catch (error) {
            console.log('使用模拟数据:', error);
        }
        return null;
    },
};

document.addEventListener('DOMContentLoaded', function() {
    DashboardApp.init();
});
