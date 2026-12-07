#include "custom_ecc.hpp"

#include <cmath>
#include <random>
#include <sstream>
#include <stdexcept>

namespace custom_ecc {
namespace {

long long mod(long long x, long long p) {
    x %= p;
    if (x < 0) x += p;
    return x;
}

long long egcd(long long a, long long b) {
    while (b != 0) {
        const long long t = a % b;
        a = b;
        b = t;
    }
    return a < 0 ? -a : a;
}
long long mod_mul(long long a, long long b, long long p) { return mod(a * b, p); }
long long mod_add(long long a, long long b, long long p) { return mod(a + b, p); }
long long mod_sub(long long a, long long b, long long p) { return mod(a - b, p); }

long long mod_inv(long long a, long long p) {
    a = mod(a, p);
    if (a == 0) throw std::runtime_error("Brak odwrotnosci modularnej na krzywej");
    long long t = 0, newt = 1;
    long long r = p, newr = a;
    while (newr != 0) {
        const long long q = r / newr;
        long long tmp = newt;
        newt = t - q * newt;
        t = tmp;
        tmp = newr;
        newr = r - q * newr;
        r = tmp;
    }
    if (r > 1) throw std::runtime_error("Element nieodwracalny modulo p");
    if (t < 0) t += p;
    return t;
}

bool is_quad_residue(long long n, long long p) {
    n = mod(n, p);
    if (n == 0) return true;
    long long exp = (p - 1) / 2, base = n, res = 1;
    while (exp > 0) {
        if (exp & 1) res = mod_mul(res, base, p);
        base = mod_mul(base, base, p);
        exp >>= 1;
    }
    return res == 1;
}

long long mod_sqrt(long long n, long long p) {
    n = mod(n, p);
    if (n == 0) return 0;
    if (p % 4 == 3) {
        long long exp = (p + 1) / 4, base = n, res = 1;
        while (exp > 0) {
            if (exp & 1) res = mod_mul(res, base, p);
            base = mod_mul(base, base, p);
            exp >>= 1;
        }
        return res;
    }
    for (long long y = 0; y < p; ++y) {
        if (mod_mul(y, y, p) == n) return y;
    }
    throw std::runtime_error("Nie znaleziono pierwiastka kwadratowego");
}

bool on_curve(const Point& pt, const CurveParams& c) {
    if (pt.infinity) return true;
    const long long left = mod_mul(pt.y, pt.y, c.p);
    const long long right = mod_add(
        mod_add(mod_mul(mod_mul(pt.x, pt.x, c.p), pt.x, c.p), mod_mul(c.a, pt.x, c.p), c.p),
        c.b, c.p);
    return left == right;
}

Point add(const Point& p, const Point& q, const CurveParams& c) {
    if (p.infinity) return q;
    if (q.infinity) return p;
    if (p.x == q.x && mod_add(p.y, q.y, c.p) == 0) return Point{true, 0, 0};

    long long lam = 0;
    if (p.x == q.x && p.y == q.y) {
        if (p.y == 0) return Point{true, 0, 0};
        const long long num = mod_add(mod_mul(3, mod_mul(p.x, p.x, c.p), c.p), c.a, c.p);
        lam = mod_mul(num, mod_inv(mod_mul(2, p.y, c.p), c.p), c.p);
    } else {
        lam = mod_mul(mod_sub(q.y, p.y, c.p), mod_inv(mod_sub(q.x, p.x, c.p), c.p), c.p);
    }
    const long long x3 = mod_sub(mod_sub(mod_mul(lam, lam, c.p), p.x, c.p), q.x, c.p);
    const long long y3 = mod_sub(mod_mul(lam, mod_sub(p.x, x3, c.p), c.p), p.y, c.p);
    return Point{false, x3, y3};
}

Point mul(long long k, const Point& p, const CurveParams& c) {
    const long long modn = c.n > 0 ? c.n : c.p;
    k = mod(k, modn);
    if (k == 0 || p.infinity) return Point{true, 0, 0};
    Point r{true, 0, 0};
    Point base = p;
    while (k > 0) {
        if (k & 1) r = add(r, base, c);
        base = add(base, base, c);
        k >>= 1;
    }
    return r;
}

long long point_order(const Point& g, const CurveParams& c, long long max_ord) {
    Point acc{true, 0, 0};
    for (long long i = 1; i <= max_ord; ++i) {
        acc = add(acc, g, c);
        if (acc.infinity) return i;
    }
    return max_ord;
}

Point find_generator(const CurveParams& c, const std::vector<Point>& pts) {
    Point best{true, 0, 0};
    long long best_ord = 0;
    for (const auto& pt : pts) {
        if (pt.infinity) continue;
        const long long ord = point_order(pt, c, static_cast<long long>(pts.size()) + 1);
        if (ord > best_ord) {
            best_ord = ord;
            best = pt;
        }
    }
    if (best.infinity) throw std::runtime_error("Nie znaleziono generatora na krzywej");
    return best;
}

std::string to_hex_byte(unsigned char b) {
    static const char* hex = "0123456789abcdef";
    return std::string{hex[(b >> 4) & 0xF], hex[b & 0xF]};
}

std::vector<unsigned char> from_hex(const std::string& hex) {
    if (hex.size() % 2 != 0) throw std::runtime_error("Nieprawidlowy hex szyfrogramu");
    auto val = [](char c) -> int {
        if (c >= '0' && c <= '9') return c - '0';
        if (c >= 'a' && c <= 'f') return c - 'a' + 10;
        if (c >= 'A' && c <= 'F') return c - 'A' + 10;
        throw std::runtime_error("Nieprawidlowy znak w hex szyfrogramu");
    };
    std::vector<unsigned char> out;
    out.reserve(hex.size() / 2);
    for (size_t i = 0; i < hex.size(); i += 2) {
        out.push_back(static_cast<unsigned char>((val(hex[i]) << 4) | val(hex[i + 1])));
    }
    return out;
}

std::vector<unsigned char> keystream_from_point(const Point& s, std::size_t len) {
    if (s.infinity) throw std::runtime_error("Punkt wspolny jest w nieskonczonosci");
    std::vector<unsigned char> out(len);
    uint64_t state = static_cast<uint64_t>(s.x + 1) * 0x9E3779B97F4A7C15ULL ^
                     static_cast<uint64_t>(s.y + 3) * 0xBF58476D1CE4E5B9ULL;
    for (std::size_t i = 0; i < len; ++i) {
        state ^= state << 13;
        state ^= state >> 7;
        state ^= state << 17;
        out[i] = static_cast<unsigned char>(state & 0xFF);
    }
    return out;
}

std::string points_json(const std::vector<Point>& pts) {
    std::ostringstream oss;
    oss << "[";
    bool first = true;
    for (const auto& p : pts) {
        if (p.infinity) continue;
        if (!first) oss << ",";
        first = false;
        oss << "{\"x\":" << p.x << ",\"y\":" << p.y << "}";
    }
    oss << "]";
    return oss.str();
}

std::string samples_json(const std::vector<std::pair<double, double>>& s) {
    std::ostringstream oss;
    oss << "[";
    for (size_t i = 0; i < s.size(); ++i) {
        if (i) oss << ",";
        oss.setf(std::ios::fixed);
        oss.precision(5);
        oss << "[" << s[i].first << "," << s[i].second << "]";
    }
    oss << "]";
    return oss.str();
}

std::string json_escape(const std::string& s) {
    std::ostringstream esc;
    for (char ch : s) {
        switch (ch) {
            case '\\': esc << "\\\\"; break;
            case '"': esc << "\\\""; break;
            case '\n': esc << "\\n"; break;
            case '\r': esc << "\\r"; break;
            case '\t': esc << "\\t"; break;
            default:
                if (static_cast<unsigned char>(ch) < 0x20) esc << ' ';
                else esc << ch;
        }
    }
    return esc.str();
}

CurveParams build_curve(std::string id, std::string name, long long p, long long a, long long b) {
    CurveParams c;
    c.id = std::move(id);
    c.name = std::move(name);
    c.p = p;
    c.a = a;
    c.b = b;
    c.equation = "y^2 = x^3 + " + std::to_string(a) + "x + " + std::to_string(b) +
                 " (mod " + std::to_string(p) + ")";
    const auto pts = all_affine_points(c);
    c.point_count = static_cast<long long>(pts.size());
    c.G = find_generator(c, pts);
    c.n = point_order(c.G, c, c.point_count + 1);
    return c;
}

}  // namespace

std::vector<std::string> available_curve_ids() {
    return {"toy97", "toy83", "toy251"};
}

CurveParams get_curve(const std::string& id) {
    // toy251: p=251, a=4, b=4 → n=257 (pierwsze) — wieksza krzywa do rysunku
    if (id == "toy83") return build_curve("toy83", "Toy-83", 83, 1, 1);
    if (id == "toy251") return build_curve("toy251", "Toy-251", 251, 4, 4);
    if (id.empty() || id == "toy97") return build_curve("toy97", "Toy-97", 97, 2, 3);
    throw std::runtime_error("Nieznana krzywa: " + id + " (dostepne: toy97, toy83, toy251)");
}

CurveParams default_curve() { return get_curve("toy97"); }

std::vector<Point> all_affine_points(const CurveParams& c) {
    std::vector<Point> pts;
    for (long long x = 0; x < c.p; ++x) {
        const long long rhs = mod_add(
            mod_add(mod_mul(mod_mul(x, x, c.p), x, c.p), mod_mul(c.a, x, c.p), c.p),
            c.b, c.p);
        if (!is_quad_residue(rhs, c.p)) continue;
        if (rhs == 0) {
            pts.push_back(Point{false, x, 0});
            continue;
        }
        const long long y = mod_sqrt(rhs, c.p);
        pts.push_back(Point{false, x, y});
        const long long y2 = mod_sub(0, y, c.p);
        if (y2 != y) pts.push_back(Point{false, x, y2});
    }
    return pts;
}

std::vector<std::pair<double, double>> real_curve_polyline(double a, double b, int samples) {
    std::vector<std::pair<double, double>> out;
    const double xmin = -3.5, xmax = 3.5;
    for (int i = 0; i < samples; ++i) {
        const double x = xmin + (xmax - xmin) * (static_cast<double>(i) / (samples - 1));
        const double rhs = x * x * x + a * x + b;
        if (rhs < 0) continue;
        const double y = std::sqrt(rhs);
        out.emplace_back(x, y);
        out.emplace_back(x, -y);
    }
    return out;
}

KeyPair generate_keypair(const CurveParams& c) {
    if (c.n <= 2) throw std::runtime_error("Nieprawidlowy rzad generatora");
    std::random_device rd;
    std::mt19937_64 gen(rd());
    std::uniform_int_distribution<long long> dist(1, c.n - 1);
    KeyPair kp;
    kp.private_key = dist(gen);
    kp.public_key = mul(kp.private_key, c.G, c);
    if (!on_curve(kp.public_key, c) || kp.public_key.infinity) {
        throw std::runtime_error("Blad generowania klucza publicznego");
    }
    return kp;
}

EncryptResult encrypt(const std::string& message,
                      const Point& public_key,
                      const CurveParams& c) {
    if (message.empty()) throw std::runtime_error("Wiadomosc nie moze byc pusta");
    if (message.size() > 200) throw std::runtime_error("Wiadomosc zbyt dluga (max 200 znakow)");
    if (!on_curve(public_key, c) || public_key.infinity) {
        throw std::runtime_error("Nieprawidlowy klucz publiczny (punkt poza krzywa)");
    }

    std::random_device rd;
    std::mt19937_64 gen(rd());
    std::uniform_int_distribution<long long> dist(1, c.n - 1);

    EncryptResult r;
    // k wzglednie pierwsze z n → zly d nigdy nie odtworzy tego samego sekretu
    do {
        r.k = dist(gen);
    } while (egcd(r.k, c.n) != 1);
    r.C1 = mul(r.k, c.G, c);
    r.shared = mul(r.k, public_key, c);
    r.curve_points = all_affine_points(c);
    r.real_curve_samples = real_curve_polyline(static_cast<double>(c.a), static_cast<double>(c.b));

    // Magiczny naglowek — zly klucz da smieci i wykryjemy to przy decrypt
    const std::string payload = std::string("ECC!") + message;
    const auto stream = keystream_from_point(r.shared, payload.size());
    r.ciphertext.clear();
    for (size_t i = 0; i < payload.size(); ++i) {
        r.ciphertext += to_hex_byte(static_cast<unsigned char>(payload[i]) ^ stream[i]);
    }
    return r;
}

DecryptResult decrypt(const Point& C1,
                      const std::string& ciphertext,
                      long long private_key,
                      const CurveParams& c) {
    DecryptResult r;
    r.curve_points = all_affine_points(c);
    r.real_curve_samples = real_curve_polyline(static_cast<double>(c.a), static_cast<double>(c.b));

    if (!on_curve(C1, c) || C1.infinity) {
        r.ok = false;
        r.error = "Punkt C1 jest nieprawidlowy lub nie lezy na wybranej krzywej";
        return r;
    }
    if (private_key <= 0 || private_key >= c.n) {
        r.ok = false;
        r.error = "Nieprawidlowy klucz prywatny d (poza zakresem 1..n-1)";
        return r;
    }
    if (ciphertext.empty()) {
        r.ok = false;
        r.error = "Pusty szyfrogram";
        return r;
    }

    try {
        r.shared = mul(private_key, C1, c);
        const auto bytes = from_hex(ciphertext);
        const auto stream = keystream_from_point(r.shared, bytes.size());
        std::string payload(bytes.size(), '\0');
        for (size_t i = 0; i < bytes.size(); ++i) {
            payload[i] = static_cast<char>(bytes[i] ^ stream[i]);
        }
        if (payload.size() < 4 || payload.substr(0, 4) != "ECC!") {
            r.ok = false;
            r.error = "Nie udało się odszyfrować — zły klucz prywatny, zły C1 albo uszkodzony szyfrogram";
            r.plaintext.clear();
            return r;
        }
        r.plaintext = payload.substr(4);
        r.ok = true;
    } catch (const std::exception& ex) {
        r.ok = false;
        r.error = ex.what();
        r.plaintext.clear();
    }
    return r;
}

std::string point_to_json(const Point& p) {
    if (p.infinity) return "{\"infinity\":true}";
    std::ostringstream oss;
    oss << "{\"infinity\":false,\"x\":" << p.x << ",\"y\":" << p.y << "}";
    return oss.str();
}

std::string curves_list_json() {
    std::ostringstream oss;
    oss << "[";
    bool first = true;
    for (const auto& id : available_curve_ids()) {
        const auto c = get_curve(id);
        if (!first) oss << ",";
        first = false;
        oss << "{"
            << "\"id\":\"" << c.id << "\","
            << "\"name\":\"" << c.name << "\","
            << "\"p\":" << c.p << ","
            << "\"a\":" << c.a << ","
            << "\"b\":" << c.b << ","
            << "\"n\":" << c.n << ","
            << "\"point_count\":" << c.point_count << ","
            << "\"equation\":\"" << json_escape(c.equation) << "\","
            << "\"G\":" << point_to_json(c.G)
            << "}";
    }
    oss << "]";
    return oss.str();
}

std::string curve_info_json(const CurveParams& c) {
    const auto pts = all_affine_points(c);
    const auto samples = real_curve_polyline(static_cast<double>(c.a), static_cast<double>(c.b));
    std::ostringstream oss;
    oss << "{"
        << "\"id\":\"" << c.id << "\","
        << "\"name\":\"" << c.name << "\","
        << "\"p\":" << c.p << ","
        << "\"a\":" << c.a << ","
        << "\"b\":" << c.b << ","
        << "\"n\":" << c.n << ","
        << "\"point_count\":" << c.point_count << ","
        << "\"equation\":\"" << json_escape(c.equation) << "\","
        << "\"G\":" << point_to_json(c.G) << ","
        << "\"points\":" << points_json(pts) << ","
        << "\"real_samples\":" << samples_json(samples)
        << "}";
    return oss.str();
}

std::string keypair_json(const KeyPair& kp, const CurveParams& c) {
    const auto pts = all_affine_points(c);
    const auto samples = real_curve_polyline(static_cast<double>(c.a), static_cast<double>(c.b));
    std::ostringstream oss;
    oss << "{"
        << "\"private_key\":" << kp.private_key << ","
        << "\"public_key\":" << point_to_json(kp.public_key) << ","
        << "\"G\":" << point_to_json(c.G) << ","
        << "\"curve\":{"
        << "\"id\":\"" << c.id << "\",\"name\":\"" << c.name << "\","
        << "\"p\":" << c.p << ",\"a\":" << c.a << ",\"b\":" << c.b
        << ",\"n\":" << c.n << ",\"point_count\":" << c.point_count
        << ",\"equation\":\"" << json_escape(c.equation) << "\"},"
        << "\"points\":" << points_json(pts) << ","
        << "\"real_samples\":" << samples_json(samples)
        << "}";
    return oss.str();
}

std::string encrypt_result_json(const EncryptResult& r, const CurveParams& c) {
    std::ostringstream oss;
    oss << "{"
        << "\"scheme\":\"Wspolny punkt na krzywej + XOR tekstu\","
        << "\"k\":" << r.k << ","
        << "\"C1\":" << point_to_json(r.C1) << ","
        << "\"shared_point\":" << point_to_json(r.shared) << ","
        << "\"ciphertext\":\"" << json_escape(r.ciphertext) << "\","
        << "\"ciphertext_hex\":\"" << json_escape(r.ciphertext) << "\","
        << "\"G\":" << point_to_json(c.G) << ","
        << "\"curve\":{"
        << "\"id\":\"" << c.id << "\",\"name\":\"" << c.name << "\","
        << "\"p\":" << c.p << ",\"a\":" << c.a << ",\"b\":" << c.b
        << ",\"n\":" << c.n << ",\"point_count\":" << c.point_count
        << ",\"equation\":\"" << json_escape(c.equation) << "\"},"
        << "\"points\":" << points_json(r.curve_points) << ","
        << "\"real_samples\":" << samples_json(r.real_curve_samples) << ","
        << "\"steps\":["
        << "{\"id\":\"G\",\"label\":\"Generator G\",\"point\":" << point_to_json(c.G) << "},"
        << "{\"id\":\"C1\",\"label\":\"C1 = k·G\",\"point\":" << point_to_json(r.C1) << "},"
        << "{\"id\":\"S\",\"label\":\"S = k·Q\",\"point\":" << point_to_json(r.shared) << "}"
        << "],"
        << "\"highlights\":{"
        << "\"G\":" << point_to_json(c.G) << ","
        << "\"C1\":" << point_to_json(r.C1) << ","
        << "\"shared\":" << point_to_json(r.shared)
        << "}}";
    return oss.str();
}

std::string decrypt_result_json(const DecryptResult& r, const CurveParams& c) {
    std::ostringstream oss;
    oss << "{"
        << "\"ok\":" << (r.ok ? "true" : "false") << ","
        << "\"plaintext\":\"" << json_escape(r.plaintext) << "\","
        << "\"error\":\"" << json_escape(r.error) << "\","
        << "\"shared_point\":" << point_to_json(r.shared) << ","
        << "\"G\":" << point_to_json(c.G) << ","
        << "\"curve\":{"
        << "\"id\":\"" << c.id << "\",\"name\":\"" << c.name << "\","
        << "\"p\":" << c.p << ",\"a\":" << c.a << ",\"b\":" << c.b
        << ",\"n\":" << c.n << ",\"point_count\":" << c.point_count
        << ",\"equation\":\"" << json_escape(c.equation) << "\"},"
        << "\"points\":" << points_json(r.curve_points) << ","
        << "\"real_samples\":" << samples_json(r.real_curve_samples) << ","
        << "\"highlights\":{"
        << "\"shared\":" << point_to_json(r.shared) << ","
        << "\"G\":" << point_to_json(c.G)
        << "}}";
    return oss.str();
}

}  // namespace custom_ecc
