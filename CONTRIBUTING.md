# Ekip çalışma düzeni

1. Her iş için GitHub Issue açın: sahibi, beklenen çıktı ve test adımı olsun.
2. Temiz çalışma alanında `main` dalını güncelleyin: `git pull --ff-only`.
3. Göreve özel dal açın: `git switch -c feat/video-reader`.
4. Yalnızca görevle ilgili dosyaları değiştirin; test ve kurulum notu ekleyin.
5. `git diff` ve `git status` ile içeriği kontrol edip ilgili dosyaları stage edin.
6. Commit ve push sonrası Pull Request açın; bir ekip arkadaşı kontrol etsin.
7. Ortak çalışan sürümü bozmadan `main` dalına birleştirin.

Doğrudan `main` üzerinde günlük geliştirme, force push ve başkasının kodunu
silerek çatışma çözme yapmayın. Çatışmayı dosyanın sahipleri birlikte çözsün.
İlk iskelet birleştirilmeden aynı klasörleri tekrar oluşturmayın.

## Pull Request açıklaması

- Ne değişti?
- Nasıl test edilir?
- Bilinen eksik nedir?
- Ortak veri biçimi veya veritabanı değişti mi?

`schemas/`, veritabanı şeması ve bağımlılık değişiklikleri ilgili modül
sahiplerine haber verilerek yapılmalıdır. API değişirse `docs/contracts.md`
de güncellenmelidir. Herkes kendi yerel ortamını ve veritabanını kullanır.
