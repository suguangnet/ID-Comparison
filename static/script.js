// 身份证比对系统前端脚本
document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('verificationForm');
    const nameInput = document.getElementById('name');
    const idCardInput = document.getElementById('idCard');
    const verifyBtn = document.getElementById('verifyBtn');
    const resultDiv = document.getElementById('result');
    const resultContent = document.getElementById('resultContent');
    const loadingDiv = document.getElementById('loading');

    // 表单提交事件处理
    form.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const name = nameInput.value.trim();
        const idCard = idCardInput.value.trim();
        
        // 输入验证
        if (!idCard) {
            showResult('请输入身份证号码', 'error');
            return;
        }
        
        // 显示加载状态
        showLoading(true);
        verifyBtn.disabled = true;
        
        try {
            // 发送验证请求
            const response = await fetch('/verify', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    name: name,
                    id_card: idCard
                })
            });
            
            const data = await response.json();
            
            // 处理返回结果
            if (data.success) {
                let message = '';
                
                // 根据返回的数据类型显示不同的结果
                if (data.id_card_info) {
                    // 仅身份证查询模式
                    if (name && name !== '*' && name !== '') {
                        // 姓名+身份证比对模式
                        message = '<h3>验证结果</h3><div class="success-message">验证成功！</div>';
                        message += `<p><strong>身份证号码：</strong>${idCard}</p>`;
                        message += `<p><strong>姓名：</strong>${name}</p>`;
                        
                        // 显示API返回的详细信息
                        if (data.province) {
                            message += `<p><strong>地区：</strong>${data.province}${data.city ? ' ' + data.city : ''}${data.county ? ' ' + data.county : ''}</p>`;
                        }
                        if (data.birthday) {
                            message += `<p><strong>生日：</strong>${data.birthday.substring(0, 4)}年${data.birthday.substring(4, 6)}月${data.birthday.substring(6, 8)}日</p>`;
                        }
                        if (data.sex) {
                            message += `<p><strong>性别：</strong>${data.sex === 'M' ? '男' : '女'}</p>`;
                        }
                        if (data.age) {
                            message += `<p><strong>年龄：</strong>${data.age}岁</p>`;
                        }
                    } else {
                        // 仅身份证结构信息解析模式
                        message = '<h3>验证结果</h3><div class="success-message">身份证结构信息解析成功！</div>';
                        message += `<p><strong>身份证号码：</strong>${idCard}</p>`;
                        
                        // 显示从身份证号解析的信息
                        if (data.id_card_info.birth_date) {
                            message += `<p><strong>生日：</strong>${data.id_card_info.birth_date}</p>`;
                        }
                        if (data.id_card_info.gender) {
                            message += `<p><strong>性别：</strong>${data.id_card_info.gender}</p>`;
                        }
                        if (data.id_card_info.length) {
                            message += `<p><strong>身份证长度：</strong>${data.id_card_info.length}</p>`;
                        }
                        if (data.region_info) {
                            message += `<p><strong>地区：</strong>${data.region_info}</p>`;
                        }
                        
                        // 添加说明信息
                        message += `<p><strong>注意：</strong>这只是从身份证号中解析的信息，非权威验证结果</p>`;
                    }
                } else {
                    // 姓名+身份证比对模式（API返回的详细信息）
                    message = '<h3>验证结果</h3><div class="success-message">验证成功！</div>';
                    message += `<p><strong>身份证号码：</strong>${idCard}</p>`;
                    message += `<p><strong>姓名：</strong>${name}</p>`;
                    
                    // 显示API返回的详细信息
                    if (data.province) {
                        message += `<p><strong>地区：</strong>${data.province}${data.city ? ' ' + data.city : ''}${data.county ? ' ' + data.county : ''}</p>`;
                    }
                    if (data.birthday) {
                        message += `<p><strong>生日：</strong>${data.birthday.substring(0, 4)}年${data.birthday.substring(4, 6)}月${data.birthday.substring(6, 8)}日</p>`;
                    }
                    if (data.sex) {
                        message += `<p><strong>性别：</strong>${data.sex === 'M' ? '男' : '女'}</p>`;
                    }
                    if (data.age) {
                        message += `<p><strong>年龄：</strong>${data.age}岁</p>`;
                    }
                }
                
                showResult(message, 'success');
            } else {
                // 对于后端返回的错误，只显示验证结果标题和错误信息，避免重复
                showResult(`<h3>验证结果</h3>${data.message || '未知错误'}`, 'error');
            }
        } catch (error) {
            console.error('请求出错:', error);
            showResult(`<h3>验证结果</h3>网络错误：${error.message || '请求失败'}`, 'error');
        } finally {
            showLoading(false);
            verifyBtn.disabled = false;
        }
    });

    // 实时验证身份证号码格式
    idCardInput.addEventListener('input', function() {
        const value = this.value.toUpperCase(); // 将字母转为大写
        // 只允许数字和X
        if (!/^[0-9Xx]*$/.test(value)) {
            this.value = value.replace(/[^0-9Xx]/g, '');
        }
    });

    // 实时验证姓名格式
    nameInput.addEventListener('input', function() {
        const value = this.value;
        // 允许中文字符和少数民族姓名中的特殊字符（如·）
        if (!/^[\u4e00-\u9fa5·.•]*$/.test(value)) {
            this.value = value.replace(/[^\u4e00-\u9fa5·.•]/g, '');
        }
    });

    // 显示结果函数
    function showResult(content, type = 'success') {
        resultDiv.style.display = 'block';
        resultContent.innerHTML = content;
        
        if (type === 'error') {
            resultDiv.className = 'result-container error';
        } else {
            resultDiv.className = 'result-container';
        }
    }

    // 显示/隐藏加载状态
    function showLoading(show) {
        if (show) {
            loadingDiv.style.display = 'block';
            resultDiv.style.display = 'none';
        } else {
            loadingDiv.style.display = 'none';
        }
    }

    // 清空结果
    function clearResult() {
        resultDiv.style.display = 'none';
    }
});