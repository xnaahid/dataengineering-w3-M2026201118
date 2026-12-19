# 🤖 Süni İntellekt İstifadəsi Hesabatı (`AI_USAGE.md`)

| Məlumat | Dəyər |
| :--- | :--- |
| **Tələbə** | Nahid Xaliqverdizadə |
| **Tələbə ID** | `M2026201118` |
| **Qrup** | `M656a` |
| **İstifadə olunan alət** | Gemini |

Bu sənəd layihənin hazırlanması prosesində süni intellekt (Sİ) alətlərindən hansı mərhələlərdə istifadə edildiyini və nəticələrin necə doğrulandığını əks etdirir.

---

## 🛠️ 1. Harada istifadə olunub?

Süni intellekt layihənin aşağıdakı texniki və analitik hissələrində köməkçi vasitə kimi tətbiq edilib:

- **Quraşdırma və arxitektura:** Layihənin qovluq strukturunun planlaşdırılması və `DuckDB` + `SQLAlchemy` quraşdırma addımlarının yoxlanılması.
- **Verilənlər bazası və ETL məntiqi:**
  - `schema.sql` — DDL məhdudiyyətlərinin (`CHECK`, `FOREIGN KEY`) qurulması.
  - `load_data.py` — parametrli yükləmə kodunun hazırlanması.
  - `apply_scd2.py` — SCD Type 2 məntiqinin strukturunun yaradılması.
- **SQL analitika və təhlükəsizlik:** Analitik sorğularda (`DENSE_RANK` + `QUALIFY`, `LAG`, anti-join, SCD 2 vs SCD 1) və `sql_injection_demo.py` nümunəsində sintaksis yoxlaması.

---

## ✅ 2. Necə yoxlanılıb və doğrulandı?

- **Lokal icra:** Bütün skriptlər və SQL sorğuları lokal **Windows** mühitində `2026201118` fərdi datası üzərində icra edilib.
- **Sübut və təsdiq:** Alınan nəticələr şəxsən yoxlanılıb və ekran görüntüləri (screenshot) ilə sənədləşdirilib.
- **Tam mənimsənilmə:** Layihədəki hər bir sorğunun və kod parçasının iş prinsipi şifahi müdafiə üçün tam başa düşülüb və mənimsənilib.
