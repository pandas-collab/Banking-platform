if self.is_internal:
            return f"Account: {self.account_number}"
        elif self.is_external:
            return f"Account: {self.account_number} | Bank: {self.bank_name} ({self.bank_code})"
        else:  # international
            info = f"Account: {self.account_number}"
            if self.iban:
                info += f" | IBAN: {self.iban}"
            if self.swift_code:
                info += f" | SWIFT: {self.swift_code}"
            if self.bank_name:
                info += f" | Bank: {self.bank_name}"
            return info