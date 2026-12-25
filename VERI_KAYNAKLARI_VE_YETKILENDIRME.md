# Veri Kaynakları ve Yetkilendirme Kaydı

Son kontrol: 21 Aralık 2026

Bu dosya, Galatasaray İstatistik Merkezi'nde kullanılabilecek veri kaynaklarını ve otomatik kullanım için gereken izinleri kaydeder. Bir sayfanın herkese açık olması veya teknik olarak erişilebilmesi, verilerin otomatik çekilmesine ya da yeniden yayımlanmasına izin verildiği anlamına gelmez.

## Güvenlik ilkesi

Bir sağlayıcı entegrasyonu ancak aşağıdakiler doğrulandıktan sonra etkinleştirilebilir:
1. Sağlayıcının güncel resmî API/entegrasyon dokümantasyonu.
2. Site/işletmeci hesabı için geçerli erişim yetkisi, API anahtarı veya yazılı izin.
3. İlgili liglerin ve sezonların lisans kapsamına girdiği.
4. Canlı veri, maç sonu verisi, tarihsel veri ve oyuncu istatistiklerinin ayrı ayrı kapsandığı.
5. Veriyi önbelleğe alma, arşivleme ve kamuya açık sitede yeniden yayımlama hakları.
6. İstek sıklığı, atıf, saklama süresi ve ticari kullanım koşulları.

Anahtarlar ve parolalar Git deposuna yazılmamalı; onaylandıktan sonra GitHub Actions Secrets gibi gizli değişkenlerde tutulmalıdır.

## Branş bazında kaynak incelemesi

| Branş | Kaynak adayı | Doğrulanan yetenek | Otomatik kullanım kararı |
|---|---|---|---|
| Kadın voleybol | TVF / VolleyStation | TVF 2024-2026 faaliyet raporu, Efeler ve Sultanlar liglerinde e-skor/canlı skor/canlı istatistik sisteminin Data Project'ten VolleyStation'a geçtiğini doğruluyor. | Resmî maç sayfaları ve istatistikler görüntülenebiliyor; dış siteye API/yeniden yayımlama izni doğrulanana kadar kapalı. |
| Erkek voleybol | TVF / VolleyStation | TVF 2024-2026 faaliyet raporu Efeler Ligi için VolleyStation geçişini açıkça doğruluyor. | Resmî maç sayfaları ve istatistikler görüntülenebiliyor; dış siteye API/yeniden yayımlama izni doğrulanana kadar kapalı. |
| Erkek basketbol | TBF; TBF'nin veri/istatistik platformu; Sportradar | TBF'nin 2022 Sportradar anlaşması duyurusu var. TBF'nin 2026 dijital platform duyurusu ve faaliyet raporu canlı skor, maç analizi, takım ve oyuncu istatistiklerini doğruluyor. | 2022 anlaşmasının güncel kapsamı ve dış geliştirici API/yeniden yayın hakkı doğrulanmadı. Kapalı. |
| Kadın basketbol | TBF; TBF'nin veri/istatistik platformu; Sportradar | TBF'nin 2022 anlaşma duyurusunda kadın ligi de yer alıyor; 2026 raporunda ortak platform anlatılıyor. | Güncel sezon kapsamı ve API/yeniden yayın yetkisi doğrulanmadı. Kapalı. |
| Tekerlekli sandalye basketbol | TBESF; Engelsizbasket; FIBA LiveStats/Genius Sports | TBESF sitesinde lig bilgileri; Engelsizbasket'te maç raporları; FIBA LiveStats uluslararası organizasyonlarda canlı istatistik sunuyor. | Türkiye Süper Ligi için yetkili canlı API veya yeniden yayın izni doğrulanmadı. TBESF'nin belgelenmemiş web servis endpoint'i otomatik kullanılmayacak. Kapalı. |
| Erkek futbol | TFF; UEFA; Hudl/Wyscout; Opta/Stats Perform | TFF resmî fikstür/sonuç sayfaları; Hudl'nin TFF ile 2025-26 ve 2026-27 sezonlarını kapsayan scouting/video veri anlaşması duyurusu mevcut. | Wyscout/Opta ticari erişim gerektirir; TFF sayfalarının otomatik yeniden kullanımı için şartlar incelenmeli. Kapalı. |
| Kadın futbol | TFF; UEFA; Hudl/Wyscout; Opta/Stats Perform | TFF ve Hudl duyurularında kadın millî takımları/ilgili futbol kapsamı anılıyor; kadın ligine ait tüm ayrıntılı API kapsamı doğrulanmadı. | Lig kapsamı ve yeniden yayın yetkisi doğrulanana kadar kapalı. |

## Kaynak dokümantasyonu

- VolleyStation kullanım kılavuzu: https://volleystation.freshdesk.com/support/solutions/articles/103000030663-volleystation-manual
- VolleyStation Referee ürün açıklaması (web/widget canlı API özelliği): https://www.linkedin.com/products/volleystation-referee/
- TVF 2024-2026 faaliyet raporu (VolleyStation geçişi): https://shgm.gsb.gov.tr/Public/images/SGM/Federasyon/60659TVF_YonetimKurulu_FaaliyetRaporu_19-10-2026.pdf\n- TVF canlı maç/fikstür sistemi: https://fikstur.tvf.org.tr/Fikst%C3%BCr\n- TVF: https://tvf.org.tr/
- TBF 2026 dijital platform duyurusu: https://www.tbf.org.tr/ligler/tbf-trkiye-basketbol-ligi/haber/turk-basketbolunun-dijital-yuzu-yenilendi-2026-01-01\n- TBF'nin Sportradar anlaşma duyurusu (08.07.2022): https://www.tbf.org.tr/haber/turkiye-basketbol-federasyonu-sportradar-ile-onemli-bir-anlasmaya-imza-atti-08072022
- TBF 2026 faaliyet raporu: https://shgm.gsb.gov.tr/Public/images/SGM/Federasyon/26890TBF_Faaliyet_Raporu.pdf
- FIBA GDAP dokümantasyonu ve abonelik/kimlik doğrulama gerekliliği: https://gdap-portal.fiba.basketball/documentation
- FIBA LiveStats: https://about.fiba.basketball/en/services/data-and-video-solutions/fiba-live-stats
- TBESF: https://www.tbesf.org.tr/
- Engelsizbasket: https://engelsizbasket.net/
- Hudl'nin TFF anlaşması (22.01.2026): https://www.hudl.com/blog/hudl-turkish-football-federation-scouting-rights-agreement
- Hudl Wyscout Data API ürünü: https://www.hudl.com/products/wyscout/data-api
- Wyscout API dokümantasyonu: https://apidocs.wyscout.com/index.html

## Mevcut otomasyonun güvenli durumu

- Önceki sonuç güncelleyici, SofaScore'un belgelenmemiş API uçlarına istek atıyordu ve son doğrulanan çalıştırmada yedi branşın tamamında HTTP 403 alıyordu.
- Önceki puan tablosu güncelleyici resmî sayfaların yanı sıra SofaScore uçlarını ve TBESF'nin belgelenmemiş JSON servis uç noktasını kullanıyordu.
- Bu nedenle otomatik sonuç ve puan tablosu veri çekme işlemleri duraklatıldı. JSON dosyaları silinmiyor veya boş veriyle değiştirilmiyor; mevcut önbellek korunuyor.
- GitHub Actions zamanlanmış çalıştırmaları durduruldu. Manuel çalıştırma yalnızca koruma/no-op kodunu yürütür.
- Yedi branşın site arayüzündeki seçimi ve mevcut sayfaları değiştirilmedi.

## Entegrasyonun açılma şartı

Her sağlayıcı için yazılı onay/API sözleşmesi veya açıkça izin veren resmî API şartları, test hesabı ve teknik dokümantasyon temin edilince ilgili branş için ayrı adaptör geliştirilebilir. Bir sağlayıcının izni diğer branş veya liglere otomatik olarak genişletilmez.

## GS+ resmî uygulaması — fikstür doğrulama kaynağı

Galatasaray Sportif A.Ş.'nin resmî GS+ uygulaması, takım güncellemeleri kapsamında maç fikstürü ve anlık istatistik sunduğunu belirtmektedir. Bu nedenle GİM'de GS+ uygulamasında görülen maç bilgileri, erişilebilir ve doğrulanabilir olduğunda resmî kulüp kaynağı olarak dikkate alınacaktır.

- Kaynak: https://apps.apple.com/tr/app/gsplus/id6741429936
- Google Play: https://play.google.com/store/apps/details?id=com.gsplus.GSPlus
- Destek: gsplus@galatasaray.org
- Uygulama mağazası açıklaması fikstür ve canlı istatistik özelliğini doğrular; ancak herkese açık bir geliştirici API'si, dışarıdan otomatik erişim yöntemi veya GİM'de yeniden yayımlama izni doğrulanmış değildir.

### GS+ bilgileriyle güncelleme kuralı

1. GS+ ekranında görülen maç, rakip ve organizasyon bilgileri doğrulanmış fikstür girdisi olarak kaydedilir.
2. GS+ üzerinde tarih veya saat sonradan değişirse yalnızca değişen alan güncellenir; diğer doğrulanmış alanlar korunur.
3. Tarih/saat uygulamada açıklanmamışsa ilgili alan tam olarak **belli değil** gösterilir; tahminî değer yazılmaz.
4. Ertelenen, saati değişen veya yeri/organizasyonu güncellenen maçlar yeni bilgiyle düzeltilir; eski değerler oynanmış maç arşivindeki kayıtları etkilemez.
5. GS+ uygulaması kullanıcı oturumu gerektirdiğinden, uygulama içeriğine bu depo veya GitHub Actions tarafından doğrudan erişilebildiği varsayılmaz. Resmî, belgelenmiş ve izinli bir entegrasyon sağlanmadan otomatik uygulama/API bağlantısı etkinleştirilmez.

## Galatasaray resmî X hesapları — branş ayrımı

- Erkek futbol: https://x.com/GalatasaraySK
- Kadın futbol: https://x.com/kadinfutbolGS
- Erkek basketbol: https://x.com/GSBasketbol
- Kadın basketbol: https://x.com/KadinBasketGS
- Kadın ve erkek voleybol: https://x.com/GSVoleybol1905 (ortak hesap)
- Tekerlekli Basketbol: https://x.com/tsbgalatasaray

Bu hesaplar yalnızca ilgili branşın herkese açık maç sonucu doğrulaması için kaynak olarak kullanılabilir. Hesaplara etiket, mention, mesaj veya bildirim gönderilmez. Kaynak adları maç kartlarında gösterilmez. Otomatik erişim ve yeniden yayımlama için platform koşulları ve gerekli izinler doğrulanmadan bağlantı etkinleştirilmez. Skorlar doğrulanmadan eklenmez; set skorları, oyuncu istatistikleri ve kadrolar izin kapsamı doğrulanana kadar eklenmez.
