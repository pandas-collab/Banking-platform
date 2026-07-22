if (errors[field]) {
      setErrors(prev => ({ ...prev, [field]: '' }));
    }
  };

  const validateStep = (step) => {
    const stepErrors = {};

    switch (step) {
      case 1:
        if (!formData.firstName.trim()) stepErrors.firstName = 'First name is required';
        if (!formData.lastName.trim()) stepErrors.lastName = 'Last name is required';
        if (!formData.email) {
          stepErrors.email = 'Email is required';
        } else if (!validateEmail(formData.email)) {
          stepErrors.email = 'Please enter a valid email address';
        }
        if (!formData.phone) {
          stepErrors.phone = 'Phone number is required';
        } else if (!validatePhone(formData.phone)) {
          stepErrors.phone = 'Please enter a valid 10-digit phone number';
        }
        if (!formData.dateOfBirth) stepErrors.dateOfBirth = 'Date of birth is required';
        if (!formData.gender) stepErrors.gender = 'Gender is required';
        
        // Age validation (minimum 18 years)
        if (formData.dateOfBirth) {
          const birthDate = new Date(formData.dateOfBirth);
          const today = new Date();
          const age = today.getFullYear() - birthDate.getFullYear();
          const monthDiff = today.getMonth() - birthDate.getMonth();
          
          if (age < 18 || (age === 18 && monthDiff < 0)) {
            stepErrors.dateOfBirth = 'You must be at least 18 years old to register';
          }
        }
        break;

      case 2:
        if (!formData.addressLine1.trim()) stepErrors.addressLine1 = 'Address line 1 is required';
        if (!formData.city.trim()) stepErrors.city = 'City is required';
        if (!formData.state) stepErrors.state = 'State is required';
        if (!formData.pincode) {
          stepErrors.pincode = 'Pincode is required';
        } else if (!/^\d{6}$/.test(formData.pincode)) {
          stepErrors.pincode = 'Please enter a valid 6-digit pincode';
        }
        break;

      case 3:
        if (!formData.password) {
          stepErrors.password = 'Password is required';
        } else if (formData.password.length < 8) {
          stepErrors.password = 'Password must be at least 8 characters long';
        } else if (!/(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]/.test(formData.password)) {
          stepErrors.password = 'Password must contain uppercase, lowercase, number and special character';
        }
        
        if (!formData.confirmPassword) {
          stepErrors.confirmPassword = 'Please confirm your password';
        } else if (formData.password !== formData.confirmPassword) {
          stepErrors.confirmPassword = 'Passwords do not match';
        }

        if (!formData.occupation) stepErrors.occupation = 'Occupation is required';
        if (!formData.annualIncome) stepErrors.annualIncome = 'Annual income is required';
        
        if (!formData.panCard) {
          stepErrors.panCard = 'PAN card number is required';
        } else if (!validatePAN(formData.panCard)) {
          stepErrors.panCard = 'Please enter a valid PAN card number';
        }
        
        if (!formData.aadhaarNumber) {
          stepErrors.aadhaarNumber = 'Aadhaar number is required';
        } else if (!validateAadhaar(formData.aadhaarNumber)) {
          stepErrors.aadhaarNumber = 'Please enter a valid 12-digit Aadhaar number';
        }
        
        if (!formData.initialDeposit) {
          stepErrors.initialDeposit = 'Initial deposit is required';
        } else if (parseFloat(formData.initialDeposit) < 1000) {
          stepErrors.initialDeposit = 'Minimum initial deposit is ₹1,000';
        }
        break;

      case 4:
        if (!formData.acceptTerms) stepErrors.acceptTerms = 'You must accept the terms and conditions';
        if (!formData.acceptPrivacy) stepErrors.acceptPrivacy = 'You must accept the privacy policy';
        break;
    }

    return stepErrors;
  };

  const handleNext = () => {
    const stepErrors = validateStep(currentStep);
    
    if (Object.keys(stepErrors).length > 0) {
      setErrors(stepErrors);
      return;
    }

    setErrors({});
    setCurrentStep(prev => prev + 1);
  };

  const handlePrevious = () => {
    setCurrentStep(prev => prev - 1);
    setErrors({});
  };

  const handleSubmit = async () => {
    const stepErrors = validateStep(4);
    
    if (Object.keys(stepErrors).length > 0) {
      setErrors(stepErrors);
      return;
    }

    setIsSubmitting(true);
    setErrors({});

    try {
      // Prepare registration data
      const registrationData = {
        firstName: formData.firstName.trim(),
        lastName: formData.lastName.trim(),
        email: formData.email.toLowerCase(),
        phone: formData.phone,
        dateOfBirth: formData.dateOfBirth,
        gender: formData.gender,
        address: {
          addressLine1: formData.addressLine1.trim(),
          addressLine2: formData.addressLine2.trim(),
          city: formData.city.trim(),
          state: formData.state,
          pincode: formData.pincode,
          country: formData.country
        },
        password: formData.password,
        occupation: formData.occupation,
        annualIncome: formData.annualIncome,
        panCard: formData.panCard.toUpperCase(),
        aadhaarNumber: formData.aadhaarNumber,
        initialDeposit: parseFloat(formData.initialDeposit),
        acceptMarketing: formData.acceptMarketing
      };

      const response = await authApi.register(registrationData);

      if (response.success) {
        showToast({
          type: 'success',
          title: 'Registration Successful',
          message: 'Please check your email for verification instructions.'
        });

        // Store email for verification page
        sessionStorage.setItem('registrationEmail', formData.email);
        
        // Navigate to email verification
        navigate('/verify-email');
      } else {
        throw new Error(response.message || 'Registration failed');
      }
    } catch (error) {
      console.error('Registration error:', error);
      
      if (error.response?.data?.errors) {
        // Handle field-specific errors from backend
        setErrors(error.response.data.errors);
      } else {
        showToast({
          type: 'error',
          title: 'Registration Failed',
          message: error.message || 'An error occurred during registration. Please try again.'
        });
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  const renderStepIndicator = () => (
    <div className="flex items-center justify-between mb-8">
      {steps.map((step, index) => {
        const Icon = step.icon;
        const isActive = currentStep === step.id;
        const isCompleted = currentStep > step.id;
        
        return (
          <div key={step.id} className="flex items-center">
            <div className={`flex items-center justify-center w-10 h-10 rounded-full border-2 transition-colors ${
              isCompleted 
                ? 'bg-green-500 border-green-500 text-white' 
                : isActive 
                  ? 'bg-blue-500 border-blue-500 text-white' 
                  : 'bg-gray-100 border-gray-300 text-gray-400'
            }`}>
              {isCompleted ? (
                <CheckCircle className="h-5 w-5" />
              ) : (
                <Icon className="h-5 w-5" />
              )}
            </div>
            <div className="ml-3 hidden sm:block">
              <div className={`text-sm font-medium ${
                isActive ? 'text-blue-600' : isCompleted ? 'text-green-600' : 'text-gray-500'
              }`}>
                {step.title}
              </div>
            </div>
            {index < steps.length - 1 && (
              <div className={`hidden sm:block w-16 h-0.5 ml-6 ${
                isCompleted ? 'bg-green-500' : 'bg-gray-200'
              }`} />
            )}
          </div>
        );
      })}
    </div>
  );

  const renderStep1 = () => (
    <div className="space-y-6">
      <div className="text-center mb-6">
        <h3 className="text-lg font-semibold text-gray-900">Personal Information</h3>
        <p className="text-gray-600 text-sm">Please provide your basic personal details</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="space-y-2">
          <Label htmlFor="firstName">First Name *</Label>
          <Input
            id="firstName"
            type="text"
            placeholder="Enter your first name"
            value={formData.firstName}
            onChange={(e) => handleInputChange('firstName', e.target.value)}
            error={errors.firstName}
            maxLength={50}
          />
          {errors.firstName && (
            <p className="text-sm text-red-600 flex items-center">
              <AlertCircle className="h-4 w-4 mr-1" />
              {errors.firstName}
            </p>
          )}
        </div>

        <div className="space-y-2">
          <Label htmlFor="lastName">Last Name *</Label>
          <Input
            id="lastName"
            type="text"
            placeholder="Enter your last name"
            value={formData.lastName}
            onChange={(e) => handleInputChange('lastName', e.target.value)}
            error={errors.lastName}
            maxLength={50}
          />
          {errors.lastName && (
            <p className="text-sm text-red-600 flex items-center">
              <AlertCircle className="h-4 w-4 mr-1" />
              {errors.lastName}
            </p>
          )}
        </div>

        <div className="space-y-2">
          <Label htmlFor="email">Email Address *</Label>
          <Input
            id="email"
            type="email"
            placeholder="Enter your email address"
            value={formData.email}
            onChange={(e) => handleInputChange('email', e.target.value)}
            error={errors.email}
          />
          {errors.email && (
            <p className="text-sm text-red-600 flex items-center">
              <AlertCircle className="h-4 w-4 mr-1" />
              {errors.email}
            </p>
          )}
        </div>

        <div className="space-y-2">
          <Label htmlFor="phone">Phone Number *</Label>
          <Input
            id="phone"
            type="tel"
            placeholder="Enter your 10-digit phone number"
            value={formData.phone}
            onChange={(e) => handleInputChange('phone', e.target.value.replace(/\D/g, '').slice(0, 10))}
            error={errors.phone}
            maxLength={10}
          />
          {errors.phone && (
            <p className="text-sm text-red-600 flex items-center">
              <AlertCircle className="h-4 w-4 mr-1" />
              {errors.phone}
            </p>
          )}
        </div>

        <div className="space-y-2">
          <Label htmlFor="dateOfBirth">Date of Birth *</Label>
          <Input
            id="dateOfBirth"
            type="date"
            value={formData.dateOfBirth}
            onChange={(e) => handleInputChange('dateOfBirth', e.target.value)}
            error={errors.dateOfBirth}
            max={new Date(Date.now() - 18 * 365 * 24 * 60 * 60 * 1000).toISOString().split('T')[0]}
          />
          {errors.dateOfBirth && (
            <p className="text-sm text-red-600 flex items-center">
              <AlertCircle className="h-4 w-4 mr-1" />
              {errors.dateOfBirth}
            </p>
          )}
        </div>

        <div className="space-y-2">
          <Label htmlFor="gender">Gender *</Label>
          <Select value={formData.gender} onValueChange={(value) => handleInputChange('gender', value)}>
            <SelectTrigger className={errors.gender ? 'border-red-500' : ''}>
              <SelectValue placeholder="Select your gender" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="Male">Male</SelectItem>
              <SelectItem value="Female">Female</SelectItem>
              <SelectItem value="Other">Other</SelectItem>
              <SelectItem value="Prefer not to say">Prefer not to say</SelectItem>
            </SelectContent>
          </Select>
          {errors.gender && (
            <p className="text-sm text-red-600 flex items-center">
              <AlertCircle className="h-4 w-4 mr-1" />
              {errors.gender}
            </p>
          )}
        </div>
      </div>
    </div>
  );

  const renderStep2 = () => (
    <div className="space-y-6">
      <div className="text-center mb-6">
        <h3 className="text-lg font-semibold text-gray-900">Address Details</h3>
        <p className="text-gray-600 text-sm">Please provide your current residential address</p>
      </div>

      <div className="space-y-6">
        <div className="space-y-2">
          <Label htmlFor="addressLine1">Address Line 1 *</Label>
          <Input
            id="addressLine1"
            type="text"
            placeholder="House No, Building Name, Street"
            value={formData.addressLine1}
            onChange={(e) => handleInputChange('addressLine1', e.target.value)}
            error={errors.addressLine1}
            maxLength={100}
          />
          {errors.addressLine1 && (
            <p className="text-sm text-red-600 flex items-center">
              <AlertCircle className="h-4 w-4 mr-1" />
              {errors.addressLine1}
            </p>
          )}
        </div>

        <div className="space-y-2">
          <Label htmlFor="addressLine2">Address Line 2</Label>
          <Input
            id="addressLine2"
            type="text"
            placeholder="Area, Locality (Optional)"
            value={formData.addressLine2}
            onChange={(e) => handleInputChange('addressLine2', e.target.value)}
            maxLength={100}
          />
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="space-y-2">
            <Label htmlFor="city">City *</Label>
            <Input
              id="city"
              type="text"
              placeholder="Enter your city"
              value={formData.city}
              onChange={(e) => handleInputChange('city', e.target.value)}
              error={errors.city}
              maxLength={50}
            />
            {errors.city && (
              <p className="text-sm text-red-600 flex items-center">
                <AlertCircle className="h-4 w-4 mr-1" />
                {errors.city}
              </p>
            )}
          </div>

          <div className="space-y-2">
            <Label htmlFor="state">State *</Label>
            <Select value={formData.state} onValueChange={(value) => handleInputChange('state', value)}>
              <SelectTrigger className={errors.state ? 'border-red-500' : ''}>
                <SelectValue placeholder="Select state" />
              </SelectTrigger>
              <SelectContent>
                {states.map(state => (
                  <SelectItem key={state} value={state}>{state}</SelectItem>
                ))}
              </SelectContent>
            </Select>
            {errors.state && (
              <p className="text-sm text-red-600 flex items-center">
                <AlertCircle className="h-4 w-4 mr-1" />
                {errors.state}
              </p>
            )}
          </div>

          <div className="space-y-2">
            <Label htmlFor="pincode">Pincode *</Label>
            <Input
              id="pincode"
              type="text"
              placeholder="6-digit pincode"
              value={formData.pincode}
              onChange={(e) => handleInputChange('pincode', e.target.value.replace(/\D/g, '').slice(0, 6))}
              error={errors.pincode}
              maxLength={6}
            />
            {errors.pincode && (
              <p className="text-sm text-red-600 flex items-center">
                <AlertCircle className="h-4 w-4 mr-1" />
                {errors.pincode}
              </p>
            )}
          </div>
        </div>

        <div className="space-y-2">
          <Label htmlFor="country">Country</Label>
          <Input
            id="country"
            type="text"
            value={formData.country}
            disabled
            className="bg-gray-50"
          />
        </div>
      </div>
    </div>
  );

  const renderStep3 = () => (
    <div className="space-y-6">
      <div className="text-center mb-6">
        <h3 className="text-lg font-semibold text-gray-900">Account & KYC Details</h3>
        <p className="text-gray-600 text-sm">Set up your account security and provide KYC information</p>
      </div>

      <div className="space-y-6">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="space-y-2">
            <Label htmlFor="password">Password *</Label>
            <div className="relative">
              <Input
                id="password"
                type={showPassword ? 'text' : 'password'}
                placeholder="Create a strong password"
                value={formData.password}
                onChange={(e) => handleInputChange('password', e.target.value)}
                error={errors.password}
              />
              <button
                type="button"
                className="absolute right-3 top-1/2 transform -translate-y-1/2 text-gray-400 hover:text-gray-600"
                onClick={() => setShowPassword(!showPassword)}
              >
                {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
              </button>
            </div>
            {errors.password && (
              <p className="text-sm text-red-600 flex items-center">
                <AlertCircle className="h-4 w-4 mr-1" />
                {errors.password}
              </p>
            )}
            <div className="text-xs text-gray-500">
              Password must contain: uppercase, lowercase, number, and special character
            </div>
          </div>

          <div className="space-y-2">
            <Label htmlFor="confirmPassword">Confirm Password *</Label>
            <div className="relative">
              <Input
                id="confirmPassword"
                type={showConfirmPassword ? 'text' : 'password'}
                placeholder="Confirm your password"
                value={formData.confirmPassword}
                onChange={(e) => handleInputChange('confirmPassword', e.target.value)}
                error={errors.confirmPassword}
              />
              <button
                type="button"
                className="absolute right-3 top-1/2 transform -translate-y-1/2 text-gray-400 hover:text-gray-600"
                onClick={() => setShowConfirmPassword(!showConfirmPassword)}
              >
                {showConfirmPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
              </button>
            </div>
            {errors.confirmPassword && (
              <p className="text-sm text-red-600 flex items-center">
                <AlertCircle className="h-4 w-4 mr-1" />
                {errors.confirmPassword}
              </p>
            )}
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="space-y-2">
            <Label htmlFor="occupation">Occupation *</Label>
            <Select value={formData.occupation} onValueChange={(value) => handleInputChange('occupation', value)}>
              <SelectTrigger className={errors.occupation ? 'border-red-500' : ''}>
                <SelectValue placeholder="Select your occupation" />
              </SelectTrigger>
              <SelectContent>
                {occupations.map(occupation => (
                  <SelectItem key={occupation} value={occupation}>{occupation}</SelectItem>
                ))}
              </SelectContent>
            </Select>
            {errors.occupation && (
              <p className="text-sm text-red-600 flex items-center">
                <AlertCircle className="h-4 w-4 mr-1" />
                {errors.occupation}
              </p>
            )}
          </div>

          <div className="space-y-2">
            <Label htmlFor="annualIncome">Annual Income *</Label>
            <Select value={formData.annualIncome} onValueChange={(value) => handleInputChange('annualIncome', value)}>
              <SelectTrigger className={errors.annualIncome ? 'border-red-500' : ''}>
                <SelectValue placeholder="Select income range" />
              </SelectTrigger>
              <SelectContent>
                {annualIncomes.map(income => (
                  <SelectItem key={income} value={income}>{income}</SelectItem>
                ))}
              </SelectContent>
            </Select>
            {errors.annualIncome && (
              <p className="text-sm text-red-600 flex items-center">
                <AlertCircle className="h-4 w-4 mr-1" />
                {errors.annualIncome}
              </p>
            )}
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="space-y-2">
            <Label htmlFor="panCard">PAN Card Number *</Label>
            <Input
              id="panCard"
              type="text"
              placeholder="ABCDE1234F"
              value={formData.panCard}
              onChange={(e) => handleInputChange('panCard', e.target.value.toUpperCase())}
              error={errors.panCard}
              maxLength={10}
            />
            {errors.panCard && (
              <p className="text-sm text-red-600 flex items-center">
                <AlertCircle className="h-4 w-4 mr-1" />
                {errors.panCard}
              </p>
            )}
          </div>

          <div className="space-y-2">
            <Label htmlFor="aadhaarNumber">Aadhaar Number *</Label>
            <Input
              id="aadhaarNumber"
              type="text"
              placeholder="1234 5678 9012"
              value={formData.aadhaarNumber}
              onChange={(e) => {
                const value = e.target.value.replace(/\D/g, '').slice(0, 12);
                const formatted = value.replace(/(\d{4})(\d{4})(\d{4})/, '$1 $2 $3').trim();
                handleInputChange('aadhaarNumber', formatted);
              }}
              error={errors.aadhaarNumber}
              maxLength={14}
            />
            {errors.aadhaarNumber && (
              <p className="text-sm text-red-600 flex items-center">
                <AlertCircle className="h-4 w-4 mr-1" />
                {errors.aadhaarNumber}
              </p>
            )}
          </div>
        </div>

        <div className="space-y-2">
          <Label htmlFor="initialDeposit">Initial Deposit Amount *</Label>
          <div className="relative">
            <IndianRupee className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 h-4 w-4" />
            <Input
              id="initialDeposit"
              type="number"
              placeholder="Minimum ₹1,000"
              value={formData.initialDeposit}
              onChange={(e) => handleInputChange('initialDeposit', e.target.value)}
              error={errors.initialDeposit}
              min="1000"
              className="pl-10"
            />
          </div>
          {errors.initialDeposit && (
            <p className="text-sm text-red-600 flex items-center">
              <AlertCircle className="h-4 w-4 mr-1" />
              {errors.initialDeposit}
            </p>
          )}
          <div className="text-xs text-gray-500">
            Minimum initial deposit required to open your account
          </div>
        </div>
      </div>
    </div>
  );

  const renderStep4 = () => (
    <div className="space-y-6">
      <div className="text-center mb-6">
        <h3 className="text-lg font-semibold text-gray-900">Review & Submit</h3>
        <p className="text-gray-600 text-sm">Please review your information and accept our terms</p>
      </div>

      <div className="space-y-6">
        {/* Summary Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Personal Information</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-gray-600">Name:</span>
                <span>{formData.firstName} {formData.lastName}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Email:</span>
                <span>{formData.email}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Phone:</span>
                <span>{formData.phone}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Date of Birth:</span>
                <span>{new Date(formData.dateOfBirth).toLocaleDateString()}</span>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="text-base">Address</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2 text-sm">
              <div className="text-gray-800">
                {formData.addressLine1}
                {formData.addressLine2 && <br />}
                {formData.addressLine2}
                <br />
                {formData.city}, {formData.state} {formData.pincode}
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="text-base">Professional Details</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-gray-600">Occupation:</span>
                <span>{formData.occupation}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Annual Income:</span>
                <span>{formData.annualIncome}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">PAN:</span>
                <span>{formData.panCard}</span>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="text-base">Account Details</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-gray-600">Initial Deposit:</span>
                <span>₹{parseFloat(formData.initialDeposit).toLocaleString()}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Account Type:</span>
                <span>Savings Account</span>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Terms and Conditions */}
        <div className="space-y-4 p-6 bg-gray-50 rounded-lg">
          <h4 className="font-semibold text-gray-900">Terms and Conditions</h4>
          
          <div className="space-y-3">
            <div className="flex items-start space-x-3">
              <Checkbox
                id="acceptTerms"
                checked={formData.acceptTerms}
                onCheckedChange={(checked) => handleInputChange('acceptTerms', checked)}
                className={errors.acceptTerms ? 'border-red-500' : ''}
              />
              <Label htmlFor="acceptTerms" className="text-sm leading-relaxed">
                I accept the <a href="/terms" className="text-blue-600 hover:underline" target="_blank">Terms and Conditions</a> and understand the account opening requirements
              </Label>
            </div>
            {errors.acceptTerms && (
              <p className="text-sm text-red-600 flex items-center ml-6">
                <AlertCircle className="h-4 w-4 mr-1" />
                {errors.acceptTerms}
              </p>
            )}

            <div className="flex items-start space-x-3">
              <Checkbox
                id="acceptPrivacy"
                checked={formData.acceptPrivacy}
                onCheckedChange={(checked) => handleInputChange('acceptPrivacy', checked)}
                className={errors.acceptPrivacy ? 'border-red-500' : ''}
              />
              <Label htmlFor="acceptPrivacy" className="text-sm leading-relaxed">
                I accept the <a href="/privacy" className="text-blue-600 hover:underline" target="_blank">Privacy Policy</a> and consent to data processing
              </Label>
            </div>
            {errors.acceptPrivacy && (
              <p className="text-sm text-red-600 flex items-center ml-6">
                <AlertCircle className="h-4 w-4 mr-1" />
                {errors.acceptPrivacy}
              </p>
            )}

            <div className="flex items-start space-x-3">
              <Checkbox
                id="acceptMarketing"
                checked={formData.acceptMarketing}
                onCheckedChange={(checked) => handleInputChange('acceptMarketing', checked)}
              />
              <Label htmlFor="acceptMarketing" className="text-sm leading-relaxed">
                I agree to receive promotional emails and SMS about banking products and services (optional)
              </Label>
            </div>
          </div>
        </div>

        <Alert>
          <Shield className="h-4 w-4" />
          <AlertDescription>
            Your information is encrypted and secure. After submission, you'll receive an email verification link to activate your account.
          </AlertDescription>
        </Alert>
      </div>
    </div>
  );

  const renderCurrentStep = () => {
    switch (currentStep) {
      case 1:
        return renderStep1();
      case 2:
        return renderStep2();
      case 3:
        return renderStep3();
      case 4:
        return renderStep4();
      default:
        return renderStep1();
    }
  };

  return (
    <div className="max-w-4xl mx-auto">
      {renderStepIndicator()}
      
      <Card>
        <CardContent className="p-8">
          {renderCurrentStep()}
          
          <div className="flex justify-between mt-8 pt-6 border-t">
            <div>
              {currentStep > 1 && (
                <Button
                  type="button"
                  variant="outline"
                  onClick={handlePrevious}
                  disabled={isSubmitting}
                >
                  Previous
                </Button>
              )}
            </div>
            
            <div className="flex space-x-4">
              <Button
                type="button"
                variant="outline"
                onClick={() => navigate('/login')}
                disabled={isSubmitting}
              >
                Back to Login
              </Button>
              
              {currentStep < 4 ? (
                <Button
                  type="button"
                  onClick={handleNext}
                  disabled={isSubmitting}
                >
                  Next
                </Button>
              ) : (
                <Button
                  type="button"
                  onClick={handleSubmit}
                  disabled={isSubmitting || !formData.acceptTerms || !formData.acceptPrivacy}
                  className="bg-blue-600 hover:bg-blue-700"
                >
                  {isSubmitting ? (
                    <div className="flex items-center">
                      <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                      Creating Account...
                    </div>
                  ) : (
                    'Create Account'
                  )}
                </Button>
              )}
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default RegisterForm;