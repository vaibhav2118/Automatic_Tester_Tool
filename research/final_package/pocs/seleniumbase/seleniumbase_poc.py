from seleniumbase import BaseCase
import os

class SeleniumBasePOC(BaseCase):
    def test_basic_automation(self):
        print("🚀 Starting SeleniumBase POC...")
        
        # 1. Open URL
        url = "https://www.google.com"
        self.open(url)
        print(f"🌐 Navigated to {url}")
        
        # 2. Simulate User Interaction
        self.type('textarea[name="q"]', "SeleniumBase Automation")
        self.click('input[name="btnK"]') # Click search button
        
        # 3. Use visual helpers (e.g., highlighting)
        print("🖱️ Using visual helpers...")
        self.highlight("h3") # Highlight search results
        
        # 4. Take Screenshot
        screenshot_name = "seleniumbase_screenshot.png"
        self.save_screenshot(screenshot_name, folder=os.path.dirname(__file__))
        print(f"📸 Screenshot saved to {os.path.dirname(__file__)}/{screenshot_name}")
        
        # 5. Verify results
        self.assert_text("SeleniumBase", "h3")
        print("✅ Verifications passed")

if __name__ == "__main__":
    # This allows running the script directly
    from pytest import main
    main([__file__, "-n", "1", "--headless"])
