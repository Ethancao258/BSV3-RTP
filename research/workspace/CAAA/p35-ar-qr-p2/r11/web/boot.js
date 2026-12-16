// Independent, ES5-compatible access guide; no dependency on app, network or camera.
(function(){
 var d=document, $=function(id){return d.getElementById(id);}, ready=false;
 var web=location.protocol==='https:'||location.protocol==='http:', wx=/MicroMessenger/i.test(navigator.userAgent||'');
 $('wxGuide').hidden=!wx;
 if(wx){$('accessHelp').open=true;}
 if(web){$('shareURL').value=location.origin+location.pathname;$('copyURL').hidden=false;}
 $('copyURL').onclick=function(){var x=$('shareURL');x.focus();x.select();try{x.setSelectionRange(0,x.value.length);}catch(e){}function manual(){$('copyResult').textContent='链接已选中，请长按复制，再粘贴到系统浏览器。';}if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(x.value).then(function(){$('copyResult').textContent='已复制网页链接。';},manual);}else{manual();}};
 window.BSVWebReady=function(){ready=true;$('appRoot').hidden=false;$('bootMessage').hidden=true;$('accessHelp').open=false;$('accessGuide').className='access-ready';var h=d.querySelector('#appRoot header');if(h)h.parentNode.insertBefore($('accessGuide'),h.nextSibling);};
 window.BSVWebFailed=function(){if(ready)return;$('bootMessage').textContent='网页未能启动。请重新打开正式链接；仍失败时使用下方人工核对方式并联系负责人。';$('accessHelp').open=true;};
 window.setTimeout(function(){if(!ready)window.BSVWebFailed();},8000);
 // Error event also catches missing/incorrectly served module resources.
 window.addEventListener('error',function(){if(!ready)window.BSVWebFailed();},true);
 if(!web&&location.protocol==='file:'){$('bootMessage').textContent='当前为本地文件。正式工作请打开负责人发送的 HTTPS 链接。';}
})();
