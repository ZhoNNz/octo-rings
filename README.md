# Octo Rings

Hypercasual bilezik sıralama oyunu. 16 ahtapot kolundaki renkli bilezikleri sırala: her kolda aynı renkten 4 bilezik toplanınca kol tamamlanır.

- **Web:** GitHub Pages üzerinden oynanır; iPhone'da Safari > Paylaş > Ana Ekrana Ekle.
- **Android:** Her `main` push'unda GitHub Actions APK derler (`tools/build-apk.sh`), siteye `octo-rings.apk` olarak koyar.

İmza anahtarı repoda değil; `KEYSTORE_B64` ve `KEYSTORE_PASS` repo secret'larında.
