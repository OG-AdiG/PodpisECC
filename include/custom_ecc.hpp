#pragma once

#include <string>
#include <utility>
#include <vector>

namespace custom_ecc {

struct Point {
    bool infinity = true;
    long long x = 0;
    long long y = 0;
};

struct CurveParams {
    std::string id = "toy97";
    std::string name = "Toy-97";
    long long p = 97;
    long long a = 2;
    long long b = 3;
    Point G{};
    long long n = 0;
    long long point_count = 0;
    std::string equation;
};

struct KeyPair {
    long long private_key = 0;
    Point public_key{};
};

struct EncryptResult {
    Point C1{};
    Point shared{};  // S = k·Q
    std::string ciphertext;  // hex (payload "ECC!" + message XOR keystream)
    long long k = 0;
    std::vector<Point> curve_points;
    std::vector<std::pair<double, double>> real_curve_samples;
};

struct DecryptResult {
    Point shared{};
    std::string plaintext;
    bool ok = true;
    std::string error;
    std::vector<Point> curve_points;
    std::vector<std::pair<double, double>> real_curve_samples;
};

[[nodiscard]] std::vector<std::string> available_curve_ids();
[[nodiscard]] CurveParams get_curve(const std::string& id);
[[nodiscard]] CurveParams default_curve();

[[nodiscard]] std::vector<Point> all_affine_points(const CurveParams& c);
[[nodiscard]] std::vector<std::pair<double, double>> real_curve_polyline(double a, double b,
                                                                         int samples = 400);

[[nodiscard]] KeyPair generate_keypair(const CurveParams& c);
[[nodiscard]] EncryptResult encrypt(const std::string& message,
                                    const Point& public_key,
                                    const CurveParams& c);
[[nodiscard]] DecryptResult decrypt(const Point& C1,
                                    const std::string& ciphertext,
                                    long long private_key,
                                    const CurveParams& c);

[[nodiscard]] std::string point_to_json(const Point& p);
[[nodiscard]] std::string curves_list_json();
[[nodiscard]] std::string curve_info_json(const CurveParams& c);
[[nodiscard]] std::string encrypt_result_json(const EncryptResult& r, const CurveParams& c);
[[nodiscard]] std::string decrypt_result_json(const DecryptResult& r, const CurveParams& c);
[[nodiscard]] std::string keypair_json(const KeyPair& kp, const CurveParams& c);

}  // namespace custom_ecc
