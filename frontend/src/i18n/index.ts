import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';

const resources = {
  en: {
    translation: {
      appName: 'CropShield Guard',
      subtitle: 'Counterfeit Pesticide Verification Platform',
      nav: {
        home: 'Home',
        scan: 'Scan Code',
        history: 'History',
        guide: 'Farmer Guide',
      },
      verdict: {
        genuine: 'VERIFIED GENUINE',
        suspicious: 'SUSPICIOUS / FAKE RISK',
        cannot_verify: 'CANNOT VERIFY',
      },
      verdictSubtitle: {
        genuine: 'Authentic Product Batch Confirmed',
        suspicious: 'Registry Mismatch or Counterfeit Signal Detected',
        cannot_verify: 'Insufficient Signal or Poor Image Quality',
      },
      actions: {
        scanNow: 'Scan Product QR / Barcode',
        enterManual: 'Enter Code Manually',
        captureLabel: 'Capture Label Photo',
        submit: 'Verify Product Authenticity',
        scanAnother: 'Scan Another Bottle',
        viewDetails: 'View Signal Snapshot',
        callHelpline: 'Contact Extension Worker',
      },
      scanner: {
        title: 'Scan QR or Barcode',
        instruction: 'Align bottle QR code within the frame',
        manualPlaceholder: 'e.g. CPD:mfg-001:prod-100:B2026-001',
        manualLabel: 'Or type barcode / QR text:',
        uploadQrFile: 'Upload QR Image File',
      },
      capture: {
        title: 'Capture Bottle Label Photo',
        instruction: 'Hold bottle steady in good light. Ensure brand name & text are clearly visible inside box.',
        retake: 'Retake Photo',
        confirm: 'Use This Photo',
      },
      processing: {
        step1: 'Parsing QR Payload & Digital Signature...',
        step2: 'Cross-checking Authoritative Registry...',
        step3: 'Executing AI Label Computer Vision Analysis...',
        step4: 'Fusing Risk Signals & Generating Verdict...',
      },
      reasons: {
        VERIFIED_GENUINE: 'Product batch and label match official manufacturer records.',
        REGISTRY_NOT_FOUND: 'Scanned code is not registered in the authentic manufacturer database.',
        BATCH_EXPIRED: 'Product batch has passed its expiry date.',
        BATCH_REVOKED: 'Product batch was recalled or revoked by manufacturer.',
        LABEL_LAYOUT_MISMATCH: 'Label layout does not match official packaging template.',
        OCR_PRODUCT_NAME_MISMATCH: 'Label text contradicts registered product name.',
        IMAGE_TOO_BLURRY: 'Photo is blurry or dark. Quality gate failed.',
        CODE_SIGNATURE_INVALID: 'Digital code structure or signature is invalid.',
        INSUFFICIENT_SIGNALS: 'Signals were insufficient to establish authenticity.',
      },
      guide: {
        title: 'Farmer Safety & Verification Guide',
        tip1Title: '1. Check the QR Seal',
        tip1Desc: 'Always ensure the QR code label is intact and not pasted over an old label.',
        tip2Title: '2. Look for Expiry Dates',
        tip2Desc: 'Do not purchase or apply pesticide bottles past their expiry date.',
        tip3Title: '3. Verify Product Color & Cap',
        tip3Desc: 'Authentic bottles have sealed tamper-evident caps and standardized color bands.',
        helplineTitle: 'Kisan Support Helpline',
        helplineNumber: '1800-180-1551 (Toll-Free)',
      },
    },
  },
  hi: {
    translation: {
      appName: 'क्रॉपशील्ड गार्ड',
      subtitle: 'नकली कीटनाशक सत्यापन मंच',
      nav: {
        home: 'होम',
        scan: 'कोड स्कैन करें',
        history: 'इतिहास',
        guide: 'किसान गाइड',
      },
      verdict: {
        genuine: 'प्रामाणिक उत्पाद (असली)',
        suspicious: 'संदेहजनक / नकली का खतरा',
        cannot_verify: 'सत्यापित करने में असमर्थ',
      },
      verdictSubtitle: {
        genuine: 'निर्माता रिकॉर्ड से प्रामाणिक बैच की पुष्टि हुई',
        suspicious: 'रजिस्ट्री विसंगति या नकली संकेत पाया गया',
        cannot_verify: 'अधूरी जानकारी या धुंधली फोटो',
      },
      actions: {
        scanNow: 'क्यूआर / बारकोड स्कैन करें',
        enterManual: 'मैन्युअल कोड दर्ज करें',
        captureLabel: 'लेबल की फोटो लें',
        submit: 'प्रामाणिकता की जांच करें',
        scanAnother: 'दूसरी बोतल स्कैन करें',
        viewDetails: 'सिग्नल विवरण देखें',
        callHelpline: 'कृषि अधिकारी से संपर्क करें',
      },
      scanner: {
        title: 'क्यूआर या बारकोड स्कैन करें',
        instruction: 'बोतल के क्यूआर कोड को फ्रेम के अंदर रखें',
        manualPlaceholder: 'उदा. CPD:mfg-001:prod-100:B2026-001',
        manualLabel: 'या बारकोड / क्यूआर टेक्स्ट टाइप करें:',
        uploadQrFile: 'क्यूआर इमेज अपलोड करें',
      },
      capture: {
        title: 'बोतल के लेबल की फोटो खींचें',
        instruction: 'अच्छी रोशनी में बोतल को स्थिर रखें। सुनिश्चित करें कि ब्रांड नाम और टेक्स्ट बॉक्स के अंदर स्पष्ट दिखे।',
        retake: 'फिर से फोटो लें',
        confirm: 'इस फोटो का उपयोग करें',
      },
      processing: {
        step1: 'क्यूआर कोड और डिजिटल हस्ताक्षर पार्स किया जा रहा है...',
        step2: 'आधिकारिक रजिस्ट्री की जांच की जा रही है...',
        step3: 'एआई लेबल कंप्यूटर विज़न विश्लेषण चल रहा है...',
        step4: 'जोखिम संकेतों को मिलाकर परिणाम निकाला जा रहा है...',
      },
      reasons: {
        VERIFIED_GENUINE: 'उत्पाद बैच और लेबल आधिकारिक निर्माता रिकॉर्ड से मेल खाते हैं।',
        REGISTRY_NOT_FOUND: 'स्कैन किया गया कोड प्रामाणिक निर्माता डेटाबेस में पंजीकृत नहीं है।',
        BATCH_EXPIRED: 'उत्पाद बैच अपनी समाप्ति तिथि पार कर चुका है।',
        BATCH_REVOKED: 'उत्पाद बैच निर्माता द्वारा वापस लिया या रद्द किया गया है।',
        LABEL_LAYOUT_MISMATCH: 'लेबल डिज़ाइन आधिकारिक पैकेजिंग से मेल नहीं खाता है।',
        OCR_PRODUCT_NAME_MISMATCH: 'लेबल पर छपा नाम पंजीकृत नाम से भिन्न है।',
        IMAGE_TOO_BLURRY: 'फोटो धुंधली या अंधेरी है। गुणवत्ता जांच विफल।',
        CODE_SIGNATURE_INVALID: 'डिजिटल कोड संरचना अमान्य है।',
        INSUFFICIENT_SIGNALS: 'प्रामाणिकता स्थापित करने के लिए पर्याप्त जानकारी नहीं है।',
      },
      guide: {
        title: 'किसान सुरक्षा एवं सत्यापन गाइड',
        tip1Title: '1. क्यूआर सील जांचें',
        tip1Desc: 'हमेशा सुनिश्चित करें कि क्यूआर कोड लेबल सुरक्षित है और पुराने लेबल पर नहीं चिपकाया गया है।',
        tip2Title: '2. समाप्ति तिथि देखें',
        tip2Desc: 'समाप्ति तिथि पार कर चुकी कीटनाशक बोतलें न खरीदें और न ही छिड़कें।',
        tip3Title: '3. ढक्कन और सील की जांच करें',
        tip3Desc: 'असली बोतलों में सीलबंद कैप और मानकीकृत रंगीन पट्टियां होती हैं।',
        helplineTitle: 'किसान सहायता हेल्पलाइन',
        helplineNumber: '1800-180-1551 (टोल-फ्री)',
      },
    },
  },
};

i18n.use(initReactI18next).init({
  resources,
  lng: 'en',
  fallbackLng: 'en',
  interpolation: {
    escapeValue: false,
  },
});

export default i18n;
