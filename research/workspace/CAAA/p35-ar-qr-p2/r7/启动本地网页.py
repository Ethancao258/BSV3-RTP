"""Run on the same computer as browser. No pip dependencies or remote traffic."""
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
from functools import partial
import webbrowser, threading
root=Path(__file__).resolve().parent/'web'
server=ThreadingHTTPServer(('127.0.0.1',8765),partial(SimpleHTTPRequestHandler,directory=str(root)))
url='http://127.0.0.1:8765/'
print('BSV AR 本机体验：'+url+'\n保持窗口开启。手机访问电脑必须使用可信HTTPS部署；本机启动不对外开放。')
threading.Timer(.3,lambda:webbrowser.open(url)).start()
try:server.serve_forever()
except KeyboardInterrupt:pass
finally:server.server_close()
