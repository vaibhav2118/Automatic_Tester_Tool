// Firebase Configuration (Placeholders)
// User should replace this with their actual Firebase project configuration
const firebaseConfig = {
    apiKey: "YOUR_API_KEY",
    authDomain: "YOUR_AUTH_DOMAIN",
    projectId: "YOUR_PROJECT_ID",
    storageBucket: "YOUR_STORAGE_BUCKET",
    messagingSenderId: "YOUR_MESSAGING_SENDER_ID",
    appId: "YOUR_APP_ID"
};

// Import the functions you need from the SDKs you need
import { initializeApp } from "https://www.gstatic.com/firebasejs/11.3.1/firebase-app.js";
import { 
    getAuth, 
    createUserWithEmailAndPassword, 
    signInWithEmailAndPassword, 
    signOut, 
    sendPasswordResetEmail, 
    onAuthStateChanged,
    GoogleAuthProvider,
    FacebookAuthProvider,
    signInWithPopup,
    sendEmailVerification,
    setPersistence,
    browserLocalPersistence,
    browserSessionPersistence
} from "https://www.gstatic.com/firebasejs/11.3.1/firebase-auth.js";

// Initialize Firebase
const app = initializeApp(firebaseConfig);
const auth = getAuth(app);

// Provider initializations
const googleProvider = new GoogleAuthProvider();
const facebookProvider = new FacebookAuthProvider();

const Auth = {
    // Flag to enable/disable demo mode bypass
    isDemoMode: true,

    async signUp(email, password, fullName) {
        if (this.isDemoMode) {
            UI.showMessage("Demo Signup successful! Redirecting...", "success");
            const mockUser = { email, displayName: fullName, uid: 'demo-' + Date.now() };
            localStorage.setItem('demoUser', JSON.stringify(mockUser));
            setTimeout(() => { window.location.href = 'dashboard.html'; }, 1000);
            return mockUser;
        }
        try {
            const userCredential = await createUserWithEmailAndPassword(auth, email, password);
            const user = userCredential.user;
            await sendEmailVerification(user);
            UI.showMessage("Signup successful! Please check your email for verification.", "success");
            return user;
        } catch (error) {
            this.handleError(error);
            throw error;
        }
    },

    async login(email, password, rememberMe) {
        if (this.isDemoMode) {
            UI.showMessage("Demo Login successful! Redirecting...", "success");
            const mockUser = { email, displayName: email.split('@')[0], uid: 'demo-' + Date.now() };
            localStorage.setItem('demoUser', JSON.stringify(mockUser));
            setTimeout(() => { window.location.href = 'dashboard.html'; }, 1000);
            return mockUser;
        }
        try {
            await setPersistence(auth, rememberMe ? browserLocalPersistence : browserSessionPersistence);
            const userCredential = await signInWithEmailAndPassword(auth, email, password);
            UI.showMessage("Login successful! Redirecting...", "success");
            setTimeout(() => { window.location.href = 'dashboard.html'; }, 1000);
            return userCredential.user;
        } catch (error) {
            this.handleError(error);
            throw error;
        }
    },

    async logout() {
        if (this.isDemoMode) {
            localStorage.removeItem('demoUser');
            window.location.href = 'index.html';
            return;
        }
        try {
            await signOut(auth);
            window.location.href = 'index.html';
        } catch (error) {
            this.handleError(error);
        }
    },

    async resetPassword(email) {
        if (this.isDemoMode) {
            UI.showMessage("Demo: Reset link sent to " + email, "success");
            return;
        }
        try {
            await sendPasswordResetEmail(auth, email);
            UI.showMessage("Reset link sent! Please check your email.", "success");
        } catch (error) {
            this.handleError(error);
        }
    },

    async loginWithGoogle() {
        if (this.isDemoMode) return this.login("google.user@example.com", "bypass");
        try {
            const result = await signInWithPopup(auth, googleProvider);
            window.location.href = 'dashboard.html';
            return result.user;
        } catch (error) {
            this.handleError(error);
        }
    },

    async loginWithFacebook() {
        if (this.isDemoMode) return this.login("facebook.user@example.com", "bypass");
        try {
            const result = await signInWithPopup(auth, facebookProvider);
            window.location.href = 'dashboard.html';
            return result.user;
        } catch (error) {
            this.handleError(error);
        }
    },

    handleError(error) {
        let message = "An error occurred. Please try again.";
        switch (error.code) {
            case 'auth/email-already-in-use': message = "This email is already registered."; break;
            case 'auth/invalid-email': message = "Invalid email address."; break;
            case 'auth/user-not-found': message = "Account not found."; break;
            case 'auth/wrong-password': message = "Wrong password."; break;
            case 'auth/weak-password': message = "Password is too weak."; break;
            case 'auth/too-many-requests': message = "Too many failed attempts. Account temporarily locked."; break;
        }
        UI.showMessage(message, 'error');
    },

    initAuthStateListener(callback) {
        // If in demo mode, check local storage first
        if (this.isDemoMode) {
            const demoUser = JSON.parse(localStorage.getItem('demoUser'));
            if (demoUser && callback) {
                callback(demoUser);
                return;
            }
        }
        
        onAuthStateChanged(auth, (user) => {
            if (user) {
                console.log("User is signed in:", user.email);
            } else {
                console.log("User is signed out");
            }
            if (callback) callback(user);
        });
    }
};

export { Auth, auth };
window.Auth = Auth; // Make available globally for simple event handling
