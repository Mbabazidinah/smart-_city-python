import urllib.request
import urllib.error

try:
    urllib.request.urlopen('http://localhost:8081/collections')
    print("OK")
except urllib.error.HTTPError as e:
    with open('error.html', 'wb') as f:
        f.write(e.read())
    print("SAVED ERROR")
