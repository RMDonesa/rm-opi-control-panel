import socket
import re
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

MCAST_GRP = '239.255.255.250'
MCAST_PORT = 3702

# XML payload to find the ONVIF media service ports
probe_xml = (
    '<?xml version="1.0" encoding="utf-8"?>'
    '<soap:Envelope xmlns:soap="http://www.w3.org/2003/05/soap-envelope" '
    'xmlns:wsa="http://schemas.xmlsoap.org/ws/2004/08/addressing" '
    'xmlns:wsd="http://schemas.xmlsoap.org/ws/2005/04/discovery">'
    '<soap:Header>'
    '<wsa:MessageID>urn:uuid:6e5e8e8e-8e8e-8e8e-8e8e-8e8e8e8e8e8e</wsa:MessageID>'
    '<wsa:To>urn:schemas-xmlsoap.org:ws:2005:04:discovery</wsa:To>'
    '<wsa:Action>http://schemas.xmlsoap.org/ws/2005/04/discovery/Probe</wsa:Action>'
    '</soap:Header>'
    '<soap:Body><wsd:Probe><wsd:Types>dn:NetworkVideoTransmitter</wsd:Types></wsd:Probe></soap:Body>'
    '</soap:Envelope>'
)

def fetch_real_rtsp_stream(onvif_url, ip):
    """Handshakes with the Xiongmai/iCSee media engine to extract live token links."""
    try:
        # Step 1: Request media channel configuration tokens
        get_profiles_xml = (
            '<?xml version="1.0" encoding="utf-8"?>'
            '<soap:Envelope xmlns:soap="http://www.w3.org/2003/05/soap-envelope" '
            'xmlns:trt="http://www.onvif.org/ver10/media/wsdl">'
            '<soap:Body><trt:GetProfiles/></soap:Body>'
            '</soap:Envelope>'
        )
        
        req = urllib.request.Request(
            onvif_url, 
            data=get_profiles_xml.encode('utf-8'), 
            headers={'Content-Type': 'application/soap+xml; charset=utf-8'}, 
            method='POST'
        )
        
        with urllib.request.urlopen(req, timeout=1.5) as res:
            xml_data = res.read().decode('utf-8', errors='ignore')
            # Extract the raw profile token (e.g., "MediaProfile_Channel1" or "000")
            tokens = re.findall(r'token=["\']([^"\']+)["\']', xml_data)
            if not tokens:
                return None
            profile_token = tokens[0]

        # Step 2: Request the true unmasked stream URI for that specific token
        get_uri_xml = f(
            '<?xml version="1.0" encoding="utf-8"?>'
            '<soap:Envelope xmlns:soap="http://www.w3.org/2003/05/soap-envelope" '
            'xmlns:trt="http://www.onvif.org/ver10/media/wsdl" '
            'xmlns:tt="http://www.onvif.org/ver10/schema">'
            '<soap:Body>'
            '<trt:GetStreamUri>'
            f'<trt:StreamSetup><tt:Stream>RTP-Unicast</tt:Stream><tt:Transport><tt:Protocol>RTSP</tt:Protocol></tt:Transport></trt:StreamSetup>'
            f'<trt:ProfileToken>{profile_token}</trt:ProfileToken>'
            '</trt:GetStreamUri>'
            '</soap:Body>'
            '</soap:Envelope>'
        )

        req_uri = urllib.request.Request(
            onvif_url, 
            data=get_uri_xml.encode('utf-8'), 
            headers={'Content-Type': 'application/soap+xml; charset=utf-8'}, 
            method='POST'
        )
        
        with urllib.request.urlopen(req_uri, timeout=1.5) as res_uri:
            xml_uri_data = res_uri.read().decode('utf-8', errors='ignore')
            # Extract the fully authorized hardware address line
            uri_match = re.search(r'<[^:>]*:Uri\b[^>]*>(.*?)</[^:>]*:Uri>', xml_uri_data)
            if uri_match:
                raw_uri = uri_match.group(1).strip()
                # Ensure it points to the physical camera IP address
                if "127.0.0.1" in raw_uri or "localhost" in raw_uri:
                    raw_uri = re.sub(r'rtsp://[^/]+', f'rtsp://{ip}:554', raw_uri)
                return raw_uri
    except Exception:
        pass
    return None

def scan():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    sock.settimeout(2.0)
    sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 2)
    discovered = []
    
    try:
        sock.sendto(probe_xml.encode('utf-8'), (MCAST_GRP, MCAST_PORT))
        while True:
            try:
                data, addr = sock.recvfrom(4096)
                res = data.decode('utf-8', errors='ignore')
                xaddr_match = re.search(r'<[^:>]*:XAddrs\b[^>]*>(.*?)</[^:>]*:XAddrs>', res)
                
                if xaddr_match:
                    ip = addr[0]
                    onvif_url = xaddr_match.group(1).split()[0]
                    
                    if "localhost" in onvif_url or "127.0.0.1" in onvif_url:
                        onvif_url = re.sub(r'http://[^/]+', f'http://{ip}:8899', onvif_url)
                    
                    # Fetch the real active link containing the live Xiongmai tokens
                    real_link = fetch_real_rtsp_stream(onvif_url, ip)
                    
                    if not real_link:
                        real_link = f"rtsp://{ip}:554/user=admin_password=_channel=0_stream=1.sdp"
                    
                    discovered.append(
                        f"📍 <b>Camera IP:</b> {ip}<br>"
                        f"🚀 <b style='color:#2dd4bf;'>go2rtc Config Link:</b><br>"
                        f"<code style='background:#0f172a; padding:6px 10px; border-radius:4px; display:block; margin-top:5px; color:#38bdf8; word-break:break-all;'>{real_link}</code>"
                    )
            except socket.timeout:
                break
    finally:
        sock.close()
    return discovered

class WebServer(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        
        if '/scan' in self.path:
            results = scan()
            if results:
                html = "<br><br>".join(results)
            else:
                html = "❌ No active ONVIF cameras detected on the network subnet."
            self.wfile.write(html.encode('utf-8'))
        else:
            self.wfile.write(b"ONVIF Core Endpoint Active.")

if __name__ == '__main__':
    HTTPServer(('0.0.0.0', 8070), WebServer).serve_forever()