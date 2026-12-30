/* GROL Field Prep settings. Never put secret API keys here. */
window.GROL_CONFIG = {
  siteName: "GROL Field Prep",
  price: 15,
  provider: "stripe",
  stripe: {
    checkoutUrl: "https://buy.stripe.com/eVq4gA8AScjn4VC3DVcIE07",
    productId: "prod_Vu74Bk552UMHSP",
    priceId: "price_1UsIqgIOhZqXcXBdLZod0M3Y",
    paymentLinkId: "plink_1UsIqiIOhZqXcXBduwTU1oE7"
  },
  // FCC examinations page: Element 1 is 24 questions, 18 to pass; Element 3 is 100 questions, 75 to pass.
  exams: {
    1: { questions: 24, pass: 18 },
    3: { questions: 100, pass: 75 }
  },
  diagnosticQuestions: 12
};
