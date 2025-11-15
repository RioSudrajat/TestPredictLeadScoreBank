const express = require("express");
const cors = require("cors");
const axios = require("axios");

const app = express();
const port = 3001;

app.use(cors());
app.use(express.json());

const ML_API_URL = "http://127.0.0.1:5000/predict";

// === DATABASE NASABAH (MOCK/PALSU) ===
const mockCustomerDatabase = [
  {
    id: 1,
    name: "Budi Santoso",
    age: 40,
    job: "admin.",
    marital: "married",
    education: "basic.6y",
    default: "no",
    housing: "no",
    loan: "no",
    contact: "telephone",
    month: "may",
    day_of_week: "mon",
    campaign: 1,
    pdays: 999,
    previous: 0,
    poutcome: "nonexistent",
    "emp.var.rate": 1.1,
    "cons.price.idx": 93.994,
    "cons.conf.idx": -36.4,
    euribor3m: 4.857,
    "nr.employed": 5191.0,
  },
  {
    id: 2,
    name: "Siti Aminah",
    age: 22,
    job: "student",
    marital: "single",
    education: "high.school",
    default: "no",
    housing: "yes",
    loan: "no",
    contact: "cellular",
    month: "mar",
    day_of_week: "tue",
    campaign: 2,
    pdays: 999,
    previous: 0,
    poutcome: "nonexistent",
    "emp.var.rate": -1.8,
    "cons.price.idx": 92.843,
    "cons.conf.idx": -50.0,
    euribor3m: 1.811,
    "nr.employed": 5099.1,
  },
  {
    id: 3,
    name: "Joko Widodo",
    age: 55,
    job: "retired",
    marital: "married",
    education: "university.degree",
    default: "no",
    housing: "no",
    loan: "no",
    contact: "cellular",
    month: "aug",
    day_of_week: "fri",
    campaign: 1,
    pdays: 3,
    previous: 1,
    poutcome: "success",
    "emp.var.rate": -2.9,
    "cons.price.idx": 92.201,
    "cons.conf.idx": -31.4,
    euribor3m: 0.879,
    "nr.employed": 5076.2,
  },
  {
    id: 4,
    name: "Dewi Lestari",
    age: 31,
    job: "services",
    marital: "single",
    education: "high.school",
    default: "no",
    housing: "yes",
    loan: "yes",
    contact: "cellular",
    month: "jul",
    day_of_week: "thu",
    campaign: 3,
    pdays: 999,
    previous: 0,
    poutcome: "nonexistent",
    "emp.var.rate": 1.4,
    "cons.price.idx": 93.918,
    "cons.conf.idx": -42.7,
    euribor3m: 4.962,
    "nr.employed": 5228.1,
  },
];

app.get("/api/leads", async (req, res) => {
  console.log("Menerima request dari React...");
  try {
    const customers = mockCustomerDatabase;

    const scoringPromises = customers.map((customer) => {
      return axios.post(ML_API_URL, customer);
    });

    const responses = await Promise.all(scoringPromises);

    const scoredLeads = customers.map((customer, index) => {
      return {
        ...customer,
        score: responses[index].data.score,
      };
    });

    const sortedLeads = scoredLeads.sort((a, b) => b.score - a.score);

    res.json(sortedLeads);
    console.log("Berhasil mengirim daftar prioritas ke React.");
  } catch (error) {
    console.error(
      "Error saat 'ngobrol' ke Python API:",
      error.response ? error.response.data : error.message
    );
    res.status(500).json({ error: "Gagal mengambil skor dari ML API" });
  }
});

app.listen(port, () => {
  console.log(
    `Node.js Backend (koordinator) jalan di http://localhost:${port}`
  );
});
