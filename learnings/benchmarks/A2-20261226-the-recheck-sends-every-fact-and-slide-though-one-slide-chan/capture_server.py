import http.server,json,sys
N=[0]
class H(http.server.BaseHTTPRequestHandler):
    def do_POST(s):
        b=s.rfile.read(int(s.headers.get('content-length',0)))
        try:j=json.loads(b)
        except: j={}
        if '/messages' in s.path and 'count' not in s.path:
            N[0]+=1; open(f'/tmp/cap/req{N[0]}.json','w').write(json.dumps({'path':s.path,'headers':dict(s.headers),'body':j}))
            ev=[('message_start',{'type':'message_start','message':{'id':f'msg_{N[0]}','type':'message','role':'assistant','model':j.get('model'),'content':[],'stop_reason':None,'stop_sequence':None,'usage':{'input_tokens':1,'output_tokens':1}}}),
            ('content_block_start',{'type':'content_block_start','index':0,'content_block':{'type':'text','text':''}}),
            ('content_block_delta',{'type':'content_block_delta','index':0,'delta':{'type':'text_delta','text':'{"score": 4}'}}),
            ('content_block_stop',{'type':'content_block_stop','index':0}),
            ('message_delta',{'type':'message_delta','delta':{'stop_reason':'end_turn','stop_sequence':None},'usage':{'output_tokens':5}}),
            ('message_stop',{'type':'message_stop'})]
            s.send_response(200);s.send_header('content-type','text/event-stream');s.end_headers()
            for n,d in ev: s.wfile.write(f'event: {n}\ndata: {json.dumps(d)}\n\n'.encode())
        else:
            s.send_response(200);s.send_header('content-type','application/json');s.end_headers();s.wfile.write(b'{}')
    do_GET=do_POST
    def log_message(*a):pass
http.server.ThreadingHTTPServer(('127.0.0.1',8899),H).serve_forever()
