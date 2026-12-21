/* نظام الحضانات — service worker للتثبيت فقط.
   مفيش أي تخزين مؤقت (كاش) هنا: كل طلب بيمشي على النت زي ما هو،
   فالسلوك أوفلاين زي ما كان بالظبط (الصفحة محتاجة نت عشان تفتح). */
self.addEventListener('install', function(){ self.skipWaiting(); });
self.addEventListener('activate', function(e){ e.waitUntil(self.clients.claim()); });
self.addEventListener('fetch', function(){ /* pass-through: no caching on purpose */ });
