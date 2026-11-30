#include <cpr/cpr.h>

#include <Eigen/Dense>
#include <chrono>
#include <iostream>
#include <nlohmann/json.hpp>
#include <string>
#include <thread>
#include <utility>

class Task {
public:
  int identifier;
  int size;
  Eigen::MatrixXd a;
  Eigen::VectorXd b;
  Eigen::VectorXd x;
  double time;

  explicit Task(int size)
      : identifier(0), size(size), a(Eigen::MatrixXd::Random(size, size)),
        b(Eigen::VectorXd::Random(size)), x(Eigen::VectorXd::Zero(size)),
        time(0.0) {}

  explicit Task(const nlohmann::json &j)
      : identifier(j.at("identifier").get<int>()),
        size(j.at("size").get<int>()), a(size, size), b(size), x(size),
        time(j.at("time").get<double>()) {
    const auto &mat = j.at("a");
    const auto &vec_b = j.at("b");
    const auto &vec_x = j.at("x");
    for (int i = 0; i < size; ++i) {
      for (int k = 0; k < size; ++k) {
        a(i, k) = mat.at(i).at(k).get<double>();
      }
      b(i) = vec_b.at(i).get<double>();
      x(i) = vec_x.at(i).get<double>();
    }
  }

  void work() {
    auto start = std::chrono::steady_clock::now();
    x = a.partialPivLu().solve(b);
    auto end = std::chrono::steady_clock::now();
    time = std::chrono::duration<double>(end - start).count();
  }

  nlohmann::json to_json() const {
    nlohmann::json mat = nlohmann::json::array();
    for (int i = 0; i < size; ++i) {
      nlohmann::json row = nlohmann::json::array();
      for (int k = 0; k < size; ++k) {
        row.push_back(a(i, k));
      }
      mat.push_back(std::move(row));
    }
    nlohmann::json vec_b = nlohmann::json::array();
    nlohmann::json vec_x = nlohmann::json::array();
    for (int i = 0; i < size; ++i) {
      vec_b.push_back(b(i));
      vec_x.push_back(x(i));
    }
    return {
        {"identifier", identifier}, {"size", size},
        {"a", std::move(mat)},      {"b", std::move(vec_b)},
        {"x", std::move(vec_x)},    {"time", time},
    };
  }
};

int main(int argc, char *argv[]) {
  std::string url = argc > 1 ? argv[1] : "http://127.0.0.1:8000";
  std::cout << "Minion C++ prêt sur " << url << std::endl;

  while (true) {
    cpr::Response response = cpr::Get(cpr::Url{url});
    if (response.status_code != 200 || response.text.empty()) {
      std::this_thread::sleep_for(std::chrono::milliseconds(200));
      continue;
    }

    nlohmann::json data = nlohmann::json::parse(response.text);
    if (data.is_null()) {
      break;
    }

    Task task(data);
    std::cout << "Traitement de la tâche " << task.identifier << " (taille "
              << task.size << ")" << std::endl;
    task.work();

    cpr::Response post =
        cpr::Post(cpr::Url{url}, cpr::Body{task.to_json().dump()},
                  cpr::Header{{"Content-Type", "application/json"}});
    if (post.status_code != 200) {
      std::cerr << "Erreur HTTP POST: " << post.status_code << std::endl;
    }
    std::cout << "Tâche " << task.identifier << " terminée en " << task.time
              << "s" << std::endl;
  }

  std::cout << "Minion C++ arrêté" << std::endl;
  return 0;
}
