import json,sys,urllib.request
import http.client
from urllib.parse import urlparse

def get_status(url):
    p=urlparse(url)
    conn=http.client.HTTPConnection(p.hostname, p.port)
    conn.request("GET", p.path or "/")
    r=conn.getresponse()
    print(url, '->', r.status)

print('--- Checking servers ---')
get_status('http://localhost:3000')
get_status('http://localhost:8000')
print('\n--- /docs preview ---')
print(urllib.request.urlopen('http://localhost:8000/docs').read()[:400].decode('utf-8','ignore'))

print('\n--- Login ---')
req=urllib.request.Request('http://localhost:8000/api/login', data=json.dumps({'login_type':'email','email':'test@example.com'}).encode(), headers={'Content-Type':'application/json'})
resp=urllib.request.urlopen(req)
text=resp.read().decode()
print(text)
obj=json.loads(text)
tok=obj.get('token')
print('token:', tok)

print('\n--- Upload (multipart form paper) ---')
boundary='----WebKitFormBoundary7MA4YWxkTrZu0gW'
lines=[]
lines.append('--'+boundary)
lines.append('Content-Disposition: form-data; name="paper"')
lines.append('')
lines.append('测试论文内容：用于系统检测和改写')
lines.append('--'+boundary+'--')
body='\r\n'.join(lines).encode('utf-8')
req=urllib.request.Request('http://localhost:8000/api/upload', data=body, headers={'Content-Type':'multipart/form-data; boundary='+boundary, 'Authorization':'Bearer '+tok})
print(urllib.request.urlopen(req).read().decode())

print('\n--- Rewrite ---')
req=urllib.request.Request('http://localhost:8000/api/ai/rewrite', data=json.dumps({'text':'这是需要改写的测试文本。研究表明AI方法有效。'}).encode(), headers={'Content-Type':'application/json','Authorization':'Bearer '+tok})
print(urllib.request.urlopen(req).read().decode())
