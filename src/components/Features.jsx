import React from 'react';
import Card from './Card';
import { motion } from 'framer-motion';

const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
        opacity: 1,
        transition: {
            staggerChildren: 0.2
        }
    }
};

const itemVariants = {
    hidden: { opacity: 0, y: 20 },
    visible: { opacity: 1, y: 0, transition: { duration: 0.5 } }
};

const Features = () => {
    return (
        <motion.div
            className="features"
            variants={containerVariants}
            initial="hidden"
            whileInView="visible"
            viewport={{ once: true, amount: 0.3 }}
        >
            <motion.div variants={itemVariants}>
                <Card
                    icon="⚡"
                    title="Real-time Coding"
                    description="Generate, debug, and refactor code in Python, JavaScript, C++, and 20+ other languages instantly."
                />
            </motion.div>
            <motion.div variants={itemVariants}>
                <Card
                    icon="🔮"
                    title="Data Prediction"
                    description="Upload your datasets and let Aura find patterns, visualize trends, and forecast future metrics."
                />
            </motion.div>
            <motion.div variants={itemVariants}>
                <Card
                    icon="🔒"
                    title="Private & Secure"
                    description="Enterprise-grade encryption ensures your data never leaves your secure environment."
                />
            </motion.div>
        </motion.div>
    );
};

export default Features;
