import { Link } from 'react-router-dom'
import { MdFlight, MdHotel, MdTrain, MdDirectionsBus } from 'react-icons/md'
import { BsSun, BsInstagram, BsTwitterX, BsFacebook } from 'react-icons/bs'
import './Footer.css'

export default function Footer() {
  return (
    <footer className="footer">
      <div className="footer__top container">
        <div className="footer__brand">
          <Link to="/" className="footer__logo">
            <span className="footer__logo-icon">✈</span>
            EasyTrip
          </Link>
          <p>Your one-stop travel booking platform. Discover the world with the best deals on flights, hotels, trains, and holiday packages.</p>
          <div className="footer__social">
            <a href="#" aria-label="Twitter"><BsTwitterX /></a>
            <a href="#" aria-label="Instagram"><BsInstagram /></a>
            <a href="#" aria-label="Facebook"><BsFacebook /></a>
          </div>
        </div>

        <div className="footer__links-col">
          <h4>Services</h4>
          <Link to="/flights"><MdFlight /> Flights</Link>
          <Link to="/hotels"><MdHotel /> Hotels</Link>
          <Link to="/trains"><MdTrain /> Trains</Link>
          <Link to="/buses"><MdDirectionsBus /> Buses</Link>
          <Link to="/holidays"><BsSun /> Holidays</Link>
        </div>

        <div className="footer__links-col">
          <h4>Company</h4>
          <a href="#">About Us</a>
          <a href="#">Careers</a>
          <a href="#">Press</a>
          <a href="#">Blog</a>
          <a href="#">Contact</a>
        </div>

        <div className="footer__links-col">
          <h4>Support</h4>
          <a href="#">Help Center</a>
          <a href="#">Privacy Policy</a>
          <a href="#">Terms of Service</a>
          <a href="#">Cancellation Policy</a>
          <a href="#">Customer Support</a>
        </div>
      </div>

      <div className="footer__bottom container">
        <p>© {new Date().getFullYear()} EasyTrip. All rights reserved.</p>
        <div className="footer__badges">
          <span className="badge badge-primary">🔒 Secure Payments</span>
          <span className="badge badge-success">✓ Verified Listings</span>
          <span className="badge badge-warning">⭐ Best Price Guarantee</span>
        </div>
      </div>
    </footer>
  )
}
