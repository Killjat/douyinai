import requests, json, time

base_url = 'http://localhost:9867'
s = requests.Session()

# 启动实例
resp = s.post(f'{base_url}/instances/launch', json={'name': 'cyberstroll跨境电商', 'mode': 'headed'}, timeout=15)
inst_id = resp.json()['id']

tab_id = None
for i in range(30):
    time.sleep(1)
    r = s.get(f'{base_url}/instances/{inst_id}/tabs', timeout=5)
    if r.status_code == 200 and r.json():
        tab_id = r.json()[0]['id']
        break

print(f'tab_id: {tab_id}')

# 导航到关注列表页
s.post(f'{base_url}/tabs/{tab_id}/navigate', json={'url': 'https://www.douyin.com/user/self'}, timeout=15)
time.sleep(5)

# 先获取当前 URL 和 data-e2e 元素
js_url = "window.location.href"
print('当前URL:', s.post(f'{base_url}/tabs/{tab_id}/evaluate', json={'expression': js_url}, timeout=5).json().get('result'))

# 找关注入口的 data-e2e
js_e2e = """
Array.from(document.querySelectorAll('[data-e2e]')).map(function(el) {
    return {k: el.getAttribute('data-e2e'), t: el.textContent.trim().slice(0, 50)};
}).filter(function(x) { return x.k.indexOf('follow') >= 0 || x.k.indexOf('fan') >= 0; })
"""
items = s.post(f'{base_url}/tabs/{tab_id}/evaluate', json={'expression': js_e2e}, timeout=10).json().get('result', [])
print('\n关注/粉丝相关 data-e2e:')
for item in items:
    print(f'  [{item["k"]}] => {item["t"]}')

# 点击关注数，进入关注列表
js_click = """
(function() {
    var el = document.querySelector('[data-e2e="user-info-follow"]');
    if (el) { el.click(); return 'clicked'; }
    return 'not found';
})()
"""
result = s.post(f'{base_url}/tabs/{tab_id}/evaluate', json={'expression': js_click}, timeout=5).json().get('result')
print(f'\n点击关注: {result}')
time.sleep(4)

print('跳转后URL:', s.post(f'{base_url}/tabs/{tab_id}/evaluate', json={'expression': js_url}, timeout=5).json().get('result'))

# 探测关注列表页的 data-e2e
js_list = """
Array.from(document.querySelectorAll('[data-e2e]')).map(function(el) {
    return {k: el.getAttribute('data-e2e'), t: el.textContent.trim().slice(0, 80)};
})
"""
items2 = s.post(f'{base_url}/tabs/{tab_id}/evaluate', json={'expression': js_list}, timeout=10).json().get('result', [])
print('\n关注列表页所有 data-e2e:')
for item in items2:
    print(f'  [{item["k"]}] => {item["t"]}')

s.post(f'{base_url}/instances/{inst_id}/stop', timeout=10)
