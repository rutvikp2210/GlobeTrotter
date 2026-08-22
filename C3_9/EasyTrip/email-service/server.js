const express    = require('express')
const nodemailer = require('nodemailer')
const cors       = require('cors')
require('dotenv').config()

const app  = express()
const PORT = process.env.EMAIL_SERVICE_PORT || 3001

app.use(cors({ origin: '*' }))
app.use(express.json())

// ── Gmail transporter ─────────────────────────────────────────────────────
const transporter = nodemailer.createTransport({
  service: 'gmail',
  auth: {
    user: process.env.GMAIL_USER,
    pass: process.env.GMAIL_APP_PASSWORD,
  },
})

transporter.verify((err) => {
  if (err) console.error('❌ Gmail connection error:', err.message)
  else     console.log(`✅ Gmail connected — sending from ${process.env.GMAIL_USER}`)
})

// ── POST /send-otp ────────────────────────────────────────────────────────
app.post('/send-otp', async (req, res) => {
  const { email, otp, username } = req.body

  if (!email || !otp)
    return res.status(400).json({ success: false, error: 'email and otp are required' })

  const mailOptions = {
    from: `"TravelEase" <${process.env.GMAIL_USER}>`,
    to: email,
    subject: '🔐 Your TravelEase Login OTP',
    html: `
      <div style="font-family:Arial,sans-serif;max-width:480px;margin:0 auto;background:#f8f9fa;border-radius:12px;overflow:hidden">
        <div style="background:linear-gradient(135deg,#6366f1,#8b5cf6);padding:32px 24px;text-align:center">
          <h1 style="color:#fff;margin:0;font-size:28px">✈ TravelEase</h1>
          <p style="color:rgba(255,255,255,0.8);margin:8px 0 0;font-size:14px">Your Travel Companion</p>
        </div>
        <div style="background:#fff;padding:32px 24px">
          <h2 style="color:#1e293b;margin:0 0 8px">Login Verification</h2>
          <p style="color:#64748b;margin:0 0 24px">
            Hi <strong>${username || 'there'}</strong>, use the OTP below to complete your login.
          </p>
          <div style="background:#f1f5f9;border:2px dashed #6366f1;border-radius:12px;padding:24px;text-align:center;margin-bottom:24px">
            <p style="color:#64748b;font-size:13px;margin:0 0 8px;text-transform:uppercase;letter-spacing:1px">One-Time Password</p>
            <div style="font-size:42px;font-weight:900;color:#6366f1;letter-spacing:14px;font-family:monospace">${otp}</div>
          </div>
          <div style="background:#fef3c7;border-left:4px solid #f59e0b;padding:12px 16px;border-radius:6px;margin-bottom:24px">
            <p style="color:#92400e;margin:0;font-size:13px">
              ⏱ Valid for <strong>10 minutes</strong> only.<br/>
              🔒 Do not share this with anyone.
            </p>
          </div>
          <p style="color:#94a3b8;font-size:12px;margin:0">
            If you did not request this, please ignore this email.
          </p>
        </div>
        <div style="background:#f1f5f9;padding:16px 24px;text-align:center">
          <p style="color:#94a3b8;font-size:12px;margin:0">© 2026 TravelEase · All rights reserved</p>
        </div>
      </div>
    `,
    text: `Hi ${username || 'there'},\n\nYour TravelEase OTP is: ${otp}\n\nValid for 10 minutes. Do not share it.\n\n— TravelEase Team`,
  }

  try {
    await transporter.sendMail(mailOptions)
    console.log(`📧 OTP [${otp}] sent to ${email}`)
    res.json({ success: true, message: 'OTP sent successfully' })
  } catch (err) {
    console.error('❌ Send failed:', err.message)
    res.status(500).json({ success: false, error: err.message })
  }
})

app.get('/health', (_, res) => res.json({ status: 'ok', sender: process.env.GMAIL_USER }))

app.listen(PORT, () => {
  console.log(`📬 Email service running → http://localhost:${PORT}`)
})
