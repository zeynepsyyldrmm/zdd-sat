# zdd-sat: ZDD tabanlı DP çözücü ve DRAT ispat kaydı

Bu depo, "ZDD tabanlı SAT çözümünde araştırma açıkları" notundaki ilk açığı, yani **ispat üretimini**, ölçülebilir hale getiren küçük bir prototiptir. Çözücü Python ile yazıldı ve dışa bağımlılığı yok.

## İçerik
1. `zddsat.py`: ZDD paketi ile ZRes tarzı değişken eleme. Klauz dağıtımı `join`, totoloji silme `notaut`, kapsanan klauz silme `minimal`/`nonsup` ile yapılır. Eleme sırası iki seçenekten biridir: `mincost` (en az |F_x|·|F_¬x|) veya `index`.
2. Proof logging: her eleme adımında yeni rezolventler RUP satırı olarak, silinen klauzlar `d` satırı olarak DRAT dosyasına yazılır.
3. `drup_check.py`: bağımsız, ileri yönlü DRUP denetleyicisi.
4. `gen.py`: güvercin yuvası, parite zinciri ve rastgele 3-SAT formülleri üretir.
5. `test_zddsat.py`: 300 rastgele formülde kaba kuvvetle karşılaştırma yapar ve UNSAT ispatlarını denetler.
6. `bench.py` ve `results.csv`: ölçümler.

## Kullanım
```
python3 zddsat.py ornek.cnf --proof ornek.drat
python3 drup_check.py ornek.cnf ornek.drat
python3 test_zddsat.py
python3 bench.py
```

## Sonuç
| Örnek | Tepe ZDD düğümü | Açık ispat satırı | Oran |
|---|---|---|---|
| php-3 | 30 | 119 | 4.0 |
| php-4 | 98 | 602 | 6.1 |
| php-5 | 367 | 3 850 | 10.5 |
| php-6 | 1 575 | 35 020 | 22.2 |
| parity-12 | 146 | 2 161 | 14.8 |
| parity-16 | 202 | 27 345 | 135.4 |
| rand3-40 | 14 028 | 98 242 | 7.0 |

Doğrulanabilecek boyuttaki tüm ispatlar denetleyiciden geçti. Ancak açık klauz yazan ispatın boyutu ZDD boyutuna göre süper-doğrusal büyüyor: güvercin yuvasında oran 4'ten 22'ye, paritede 135'e çıkıyor. Bu ölçüm, nottaki iddiayı sayıyla destekliyor: klauzları tek tek yazan bir DRAT ispatı, sıkıştırmanın kazancını yok eder.

## Sonraki adım
Her ZDD düğümüne (l, hi, lo) bir genişletme değişkeni tanımlanmalı, yani `e ↔ (l ∨ F_hi) ∧ F_lo`. `join` ve `minimal` özyinelemeleri de düğüm başına sabit sayıda ER/LRAT adımıyla gerekçelendirilmeli. Böylece ispat boyutu ZDD boyutunda polinom kalır. Bu prototip, o çalışma için doğruluk ve ölçüm altyapısını sağlıyor.

## Sınırlar
Python sürümü yavaş olduğu için ölçümler küçük örneklerle sınırlı kaldı: php-7 bellek sınırını aştı. Ölçümler LRAT veya drat-trim yerine yerel DRUP denetleyicisiyle yapıldı.
