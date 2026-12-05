import { useEffect, useState } from "react";

type Scene = {
  id: number;
  time: string;
  visual: string;
  caption: string;
  narration: string[];
  sound: string;
};

const scenes: Scene[] = [
  {
    id: 1,
    time: "00:00–00:08",
    visual: "ليل، أسوار حجرية، نيران على البرج، ريح على البحر.",
    caption: "تاجوراء — 1536",
    narration: [
      "ليلةٌ من ليالي سنة ألفٍ وخمسمئةٍ وستٍّ وثلاثين.",
      "برجٌ قرب أسوار طرابلس، يحاصره الفرسان بدروعهم.",
      "وفي داخله رجلٌ يقاتل حتى آخر نفس.",
    ],
    sound: "ريح، موج، وقع خطوات معدنية.",
  },
  {
    id: 2,
    time: "00:08–00:20",
    visual: "معركة أبادبوس. القائد يرفع سيفه بين الرماح، والفرسان يتقدمون من الجهة المقابلة.",
    caption: "معركة أبادبوس — 1536",
    narration: [
      "في أبادبوس، دافع عن تاجوراء.",
      "وحاصر أسوار طرابلس، وضغط على فرسان مالطا حتى يخرجوا منها.",
    ],
    sound: "طبول بعيدة، صيحات، صوت معدن يصطدم بالمعدن.",
  },
  {
    id: 3,
    time: "00:20–00:32",
    visual: "القائد وسط الدخان، الفرسان يتراجعون خلف درعهم الأبيض.",
    caption: "فرسان مالطا: شيطان تاجوراء المرعب",
    narration: [
      "هكذا سمّاه فرسان مالطا: شيطانَ تاجوراء المرعب.",
      "ويقال إن أسماء الرجال تُنسى، أما الألقاب فتبقى في الكتب.",
    ],
    sound: "صمت قصير، ثم وقع خطوة واحدة.",
  },
  {
    id: 4,
    time: "00:32–00:42",
    visual: "وجه القائد في الظل، والمشعل يضيء نصفه فقط.",
    caption: "خير الدين قرمان — كوكسيدوبولو",
    narration: ["اسمه خير الدين قرمان.", "وفي تاجوراء يُعرف بكوكسيدوبولو."],
    sound: "نفس عميق، ثم هدوء.",
  },
  {
    id: 5,
    time: "00:42–00:50",
    visual: "البرج يغيب في الظلام، ثم شاشة سوداء.",
    caption: "لماذا لم يبقَ من اسمه إلا اللقب؟",
    narration: ["فمن هذا الرجل؟", "ولماذا لم يبقَ من اسمه إلا اللقب؟"],
    sound: "صوت الريح يخفت حتى يتوقف.",
  },
];

const notes = [
  "التاريخ 1536 على المشهدين 1 و2 كما طُلب، ولا يوجد مصدر منشور لمعركة أبادبوس بهذا التاريخ.",
  "حصار فرسان مالطا لطرابلس: كانوا فيها من 1530 حتى سقوطها سنة 1551. ادعاء الضغط عليهم لإخراجهم في 1536 يحتاج مصدراً.",
  "لقب «شيطان تاجوراء المرعب» منسوب إلى فرسان مالطا بحسب الطلب، ولم يُتحقق منه بعد.",
  "النص مستوحى من ملف الوثائقي وليس منقولاً منه حرفياً.",
];

function Index() {
  const [shown, setShown] = useState(false);
  useEffect(() => {
    const t = setTimeout(() => setShown(true), 50);
    return () => clearTimeout(t);
  }, []);

  return (
    <div
      dir="rtl"
      style={{
        minHeight: "100vh",
        background: "#080605",
        color: "#F0E4C8",
        fontFamily: "Amiri, 'Noto Naskh Arabic', serif",
        lineHeight: 1.9,
      }}
    >
      <link
        rel="stylesheet"
        href="https://fonts.googleapis.com/css2?family=Amiri:wght@400;700&display=swap"
      />
      <main style={{ maxWidth: 720, margin: "0 auto", padding: "56px 20px 80px" }}>
        <header style={{ textAlign: "center", marginBottom: 40 }}>
          <p style={{ color: "#A89B80", margin: 0 }}>كوكسيدوبولو · المقطع 1</p>
          <h1 style={{ color: "#D6B46E", fontSize: 40, fontWeight: 700, margin: "8px 0" }}>
            نص درامي (00:00–00:50)
          </h1>
          <p style={{ color: "#A89B80", margin: 0 }}>
            دراما تاريخية مستوحاة من أحداث حقيقية
          </p>
        </header>

        {scenes.map((s, i) => (
          <section
            key={s.id}
            style={{
              background: "#14100C",
              border: "1px solid #2A2219",
              borderRadius: 12,
              padding: "24px 26px",
              marginBottom: 20,
              opacity: shown ? 1 : 0,
              transform: shown ? "none" : "translateY(12px)",
              transition: `opacity 600ms ${i * 120}ms, transform 600ms ${i * 120}ms`,
            }}
          >
            <div style={{ display: "flex", justifyContent: "space-between", color: "#A89B80", fontSize: 15 }}>
              <span>المشهد {s.id}</span>
              <span dir="ltr">{s.time}</span>
            </div>
            <p style={{ margin: "12px 0 4px", color: "#A89B80" }}>الصورة: {s.visual}</p>
            <p style={{ margin: "8px 0", color: "#D6B46E", fontSize: 22, fontWeight: 700 }}>
              على الشاشة: {s.caption}
            </p>
            <div style={{ borderRight: "3px solid #D6B46E", paddingRight: 16, margin: "12px 0" }}>
              {s.narration.map((line, j) => (
                <p key={j} style={{ margin: "6px 0", fontSize: 20 }}>
                  {line}
                </p>
              ))}
            </div>
            <p style={{ margin: "8px 0 0", color: "#A89B80", fontSize: 15 }}>المؤثرات: {s.sound}</p>
          </section>
        ))}

        <section
          style={{
            border: "1px solid #8B2E2E",
            borderRadius: 12,
            padding: "22px 26px",
            marginTop: 36,
          }}
        >
          <h2 style={{ color: "#D6B46E", fontSize: 24, margin: "0 0 10px" }}>ملاحظات قبل النشر</h2>
          <ul style={{ paddingRight: 20, margin: 0 }}>
            {notes.map((n, i) => (
              <li key={i} style={{ margin: "8px 0" }}>
                {n}
              </li>
            ))}
          </ul>
        </section>

        <footer style={{ textAlign: "center", color: "#A89B80", marginTop: 48, fontSize: 15 }}>
          جميع الحقوق محفوظة © مؤسسة قمت – د. رجب البربار
        </footer>
      </main>
    </div>
  );
}

export default Index;
