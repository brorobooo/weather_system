/**
 * 认证页面动态背景效果
 * 包含粒子效果和动态波浪效果
 */

// 粒子系统
class ParticleSystem {
    constructor(canvas, options = {}) {
        this.canvas = canvas;
        this.ctx = canvas.getContext('2d');
        this.particles = [];
        this.options = Object.assign({
            particleCount: 100,
            particleColor: 'rgba(24, 144, 255, 0.5)',
            particleSize: { min: 1, max: 3 },
            particleSpeed: { min: 0.1, max: 0.5 },
            lineColor: 'rgba(24, 144, 255, 0.2)',
            lineDistance: 150,
            interactive: true,
            mouseEffect: 100
        }, options);

        this.mouse = {
            x: null,
            y: null,
            radius: this.options.mouseEffect
        };

        this.resize();
        this.init();
        this.animate();

        // 事件监听
        window.addEventListener('resize', () => this.resize());
        
        if (this.options.interactive) {
            this.canvas.addEventListener('mousemove', (e) => {
                this.mouse.x = e.x;
                this.mouse.y = e.y;
            });
            
            this.canvas.addEventListener('mouseout', () => {
                this.mouse.x = null;
                this.mouse.y = null;
            });
        }
    }

    resize() {
        this.canvas.width = window.innerWidth;
        this.canvas.height = window.innerHeight;
        
        // 如果已经有粒子，重新初始化
        if (this.particles.length > 0) {
            this.particles = [];
            this.init();
        }
    }

    init() {
        // 创建粒子
        for (let i = 0; i < this.options.particleCount; i++) {
            this.particles.push({
                x: Math.random() * this.canvas.width,
                y: Math.random() * this.canvas.height,
                radius: Math.random() * (this.options.particleSize.max - this.options.particleSize.min) + this.options.particleSize.min,
                color: this.options.particleColor,
                speedX: Math.random() * (this.options.particleSpeed.max - this.options.particleSpeed.min) + this.options.particleSpeed.min * (Math.random() > 0.5 ? 1 : -1),
                speedY: Math.random() * (this.options.particleSpeed.max - this.options.particleSpeed.min) + this.options.particleSpeed.min * (Math.random() > 0.5 ? 1 : -1)
            });
        }
    }

    draw() {
        this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
        
        // 绘制粒子
        this.particles.forEach(particle => {
            this.ctx.beginPath();
            this.ctx.arc(particle.x, particle.y, particle.radius, 0, Math.PI * 2);
            this.ctx.fillStyle = particle.color;
            this.ctx.fill();
        });
        
        // 绘制连接线
        for (let i = 0; i < this.particles.length; i++) {
            for (let j = i + 1; j < this.particles.length; j++) {
                const dx = this.particles[i].x - this.particles[j].x;
                const dy = this.particles[i].y - this.particles[j].y;
                const distance = Math.sqrt(dx * dx + dy * dy);
                
                if (distance < this.options.lineDistance) {
                    this.ctx.beginPath();
                    this.ctx.strokeStyle = this.options.lineColor;
                    this.ctx.lineWidth = 0.5;
                    this.ctx.globalAlpha = 1 - (distance / this.options.lineDistance);
                    this.ctx.moveTo(this.particles[i].x, this.particles[i].y);
                    this.ctx.lineTo(this.particles[j].x, this.particles[j].y);
                    this.ctx.stroke();
                    this.ctx.globalAlpha = 1;
                }
            }
        }
    }

    update() {
        this.particles.forEach(particle => {
            // 更新位置
            particle.x += particle.speedX;
            particle.y += particle.speedY;
            
            // 边界检查
            if (particle.x < 0 || particle.x > this.canvas.width) {
                particle.speedX = -particle.speedX;
            }
            
            if (particle.y < 0 || particle.y > this.canvas.height) {
                particle.speedY = -particle.speedY;
            }
            
            // 鼠标交互
            if (this.options.interactive && this.mouse.x !== null && this.mouse.y !== null) {
                const dx = particle.x - this.mouse.x;
                const dy = particle.y - this.mouse.y;
                const distance = Math.sqrt(dx * dx + dy * dy);
                
                if (distance < this.mouse.radius) {
                    const angle = Math.atan2(dy, dx);
                    const force = (this.mouse.radius - distance) / this.mouse.radius;
                    
                    particle.x += Math.cos(angle) * force * 2;
                    particle.y += Math.sin(angle) * force * 2;
                }
            }
        });
    }

    animate() {
        this.update();
        this.draw();
        requestAnimationFrame(() => this.animate());
    }
}

// 波浪效果
class WaveEffect {
    constructor(canvas, options = {}) {
        this.canvas = canvas;
        this.ctx = canvas.getContext('2d');
        this.options = Object.assign({
            waveCount: 3,
            waveColors: [
                'rgba(24, 144, 255, 0.2)',
                'rgba(24, 144, 255, 0.15)',
                'rgba(24, 144, 255, 0.1)'
            ],
            waveHeight: 50,
            waveLength: 200,
            waveSpeed: 0.02,
            position: 'bottom' // 'bottom' or 'top'
        }, options);

        this.waves = [];
        this.resize();
        this.init();
        this.animate();

        window.addEventListener('resize', () => this.resize());
    }

    resize() {
        this.canvas.width = window.innerWidth;
        this.canvas.height = window.innerHeight;
        
        // 如果已经有波浪，重新初始化
        if (this.waves.length > 0) {
            this.waves = [];
            this.init();
        }
    }

    init() {
        // 创建波浪
        for (let i = 0; i < this.options.waveCount; i++) {
            this.waves.push({
                color: this.options.waveColors[i % this.options.waveColors.length],
                points: [],
                phase: Math.random() * Math.PI * 2,
                speed: this.options.waveSpeed * (1 + i * 0.1)
            });
            
            // 创建波浪点
            const points = Math.ceil(this.canvas.width / this.options.waveLength * 2) + 2;
            for (let j = 0; j <= points; j++) {
                const x = j * this.canvas.width / points;
                const y = 0;
                this.waves[i].points.push({ x, y });
            }
        }
    }

    draw() {
        this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
        
        // 绘制每个波浪
        this.waves.forEach((wave, index) => {
            const height = this.options.waveHeight * (1 - index * 0.1);
            
            this.ctx.beginPath();
            
            // 设置起点
            if (this.options.position === 'bottom') {
                this.ctx.moveTo(0, this.canvas.height);
            } else {
                this.ctx.moveTo(0, 0);
            }
            
            // 绘制波浪点
            wave.points.forEach(point => {
                this.ctx.lineTo(point.x, point.y);
            });
            
            // 闭合路径
            if (this.options.position === 'bottom') {
                this.ctx.lineTo(this.canvas.width, this.canvas.height);
                this.ctx.lineTo(0, this.canvas.height);
            } else {
                this.ctx.lineTo(this.canvas.width, 0);
                this.ctx.lineTo(0, 0);
            }
            
            this.ctx.fillStyle = wave.color;
            this.ctx.fill();
        });
    }

    update() {
        this.waves.forEach(wave => {
            wave.phase += wave.speed;
            
            wave.points.forEach((point, i) => {
                const x = i * this.canvas.width / wave.points.length;
                const sinValue = Math.sin(x / this.options.waveLength + wave.phase);
                
                if (this.options.position === 'bottom') {
                    point.y = this.canvas.height - this.options.waveHeight - sinValue * this.options.waveHeight;
                } else {
                    point.y = this.options.waveHeight + sinValue * this.options.waveHeight;
                }
            });
        });
    }

    animate() {
        this.update();
        this.draw();
        requestAnimationFrame(() => this.animate());
    }
}

// 星空效果
class StarryBackground {
    constructor(canvas, options = {}) {
        this.canvas = canvas;
        this.ctx = canvas.getContext('2d');
        this.stars = [];
        this.options = Object.assign({
            starCount: 150,
            starColor: 'rgba(255, 255, 255, 0.8)',
            starSize: { min: 0.5, max: 2 },
            twinkleSpeed: 0.05,
            shootingStars: true,
            shootingStarInterval: 5000 // 每隔多少毫秒出现一颗流星
        }, options);

        this.resize();
        this.init();
        this.animate();
        
        if (this.options.shootingStars) {
            this.shootingStarTimer = setInterval(() => this.createShootingStar(), this.options.shootingStarInterval);
        }

        window.addEventListener('resize', () => this.resize());
    }

    resize() {
        this.canvas.width = window.innerWidth;
        this.canvas.height = window.innerHeight;
        
        if (this.stars.length > 0) {
            this.stars = [];
            this.init();
        }
    }

    init() {
        // 创建星星
        for (let i = 0; i < this.options.starCount; i++) {
            this.stars.push({
                x: Math.random() * this.canvas.width,
                y: Math.random() * this.canvas.height,
                radius: Math.random() * (this.options.starSize.max - this.options.starSize.min) + this.options.starSize.min,
                color: this.options.starColor,
                twinkle: Math.random() * Math.PI * 2,
                twinkleSpeed: this.options.twinkleSpeed * (0.5 + Math.random())
            });
        }
    }

    createShootingStar() {
        const shootingStar = {
            x: Math.random() * this.canvas.width,
            y: 0,
            length: Math.random() * 80 + 50,
            speed: Math.random() * 10 + 10,
            angle: Math.PI / 4 + Math.random() * Math.PI / 8,
            life: 1,
            decay: 0.02
        };
        
        this.stars.push(shootingStar);
    }

    draw() {
        this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
        
        // 绘制星星
        this.stars.forEach(star => {
            if (star.life !== undefined) {
                // 这是一颗流星
                if (star.life <= 0) return;
                
                const tailX = star.x - Math.cos(star.angle) * star.length * star.life;
                const tailY = star.y + Math.sin(star.angle) * star.length * star.life;
                
                const gradient = this.ctx.createLinearGradient(star.x, star.y, tailX, tailY);
                gradient.addColorStop(0, `rgba(255, 255, 255, ${star.life})`);
                gradient.addColorStop(1, 'rgba(255, 255, 255, 0)');
                
                this.ctx.beginPath();
                this.ctx.moveTo(star.x, star.y);
                this.ctx.lineTo(tailX, tailY);
                this.ctx.strokeStyle = gradient;
                this.ctx.lineWidth = 2;
                this.ctx.stroke();
            } else {
                // 这是一颗普通星星
                this.ctx.beginPath();
                this.ctx.arc(star.x, star.y, star.radius * (0.5 + Math.abs(Math.sin(star.twinkle)) * 0.5), 0, Math.PI * 2);
                this.ctx.fillStyle = star.color;
                this.ctx.fill();
            }
        });
    }

    update() {
        this.stars.forEach((star, index) => {
            if (star.life !== undefined) {
                // 更新流星
                star.x += Math.cos(star.angle) * star.speed;
                star.y -= Math.sin(star.angle) * star.speed;
                star.life -= star.decay;
                
                // 如果流星消失，从数组中移除
                if (star.life <= 0 || star.x > this.canvas.width || star.y > this.canvas.height) {
                    this.stars.splice(index, 1);
                }
            } else {
                // 更新普通星星的闪烁
                star.twinkle += star.twinkleSpeed;
            }
        });
    }

    animate() {
        this.update();
        this.draw();
        requestAnimationFrame(() => this.animate());
    }
}

// 初始化背景效果
function initAuthBackground() {
    // 创建粒子背景画布
    const particleCanvas = document.createElement('canvas');
    particleCanvas.classList.add('auth-background-canvas', 'particles-canvas');
    document.body.appendChild(particleCanvas);
    
    // 创建波浪背景画布
    const waveCanvas = document.createElement('canvas');
    waveCanvas.classList.add('auth-background-canvas', 'waves-canvas');
    document.body.appendChild(waveCanvas);
    
    // 创建星空背景画布
    const starCanvas = document.createElement('canvas');
    starCanvas.classList.add('auth-background-canvas', 'stars-canvas');
    document.body.appendChild(starCanvas);
    
    // 初始化效果
    const particles = new ParticleSystem(particleCanvas, {
        particleCount: 80,
        particleColor: 'rgba(24, 144, 255, 0.4)',
        lineColor: 'rgba(24, 144, 255, 0.2)',
        lineDistance: 150
    });
    
    const waves = new WaveEffect(waveCanvas, {
        waveCount: 3,
        waveColors: [
            'rgba(24, 144, 255, 0.1)',
            'rgba(24, 144, 255, 0.07)',
            'rgba(24, 144, 255, 0.04)'
        ],
        waveHeight: 100,
        position: 'bottom'
    });
    
    const stars = new StarryBackground(starCanvas, {
        starCount: 100,
        starColor: 'rgba(255, 255, 255, 0.7)',
        shootingStars: true,
        shootingStarInterval: 3000
    });
    
    // 添加鼠标移动时的视差效果
    document.addEventListener('mousemove', (e) => {
        const moveX = (e.clientX - window.innerWidth / 2) / 50;
        const moveY = (e.clientY - window.innerHeight / 2) / 50;
        
        document.querySelectorAll('.auth-background-canvas').forEach((canvas, index) => {
            const depth = (index + 1) * 0.2;
            canvas.style.transform = `translate(${moveX * depth}px, ${moveY * depth}px)`;
        });
        
        // 卡片的反向移动，创造视差效果
        const authCard = document.querySelector('.auth-card');
        if (authCard) {
            authCard.style.transform = `translate(${-moveX * 0.1}px, ${-moveY * 0.1}px)`;
        }
    });
}

// 当DOM加载完成后初始化背景
document.addEventListener('DOMContentLoaded', initAuthBackground);
