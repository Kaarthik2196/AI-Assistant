import React from 'react';
import { motion } from 'framer-motion';
import ChatMockup from './ChatMockup';

const Hero = ({ setPromptHistory, selectedPromptObj }) => {
    return (
        <motion.div
            className="hero"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8, ease: "easeOut" }}
        >
            <div className="glow-blob"></div>




            <ChatMockup setPromptHistory={setPromptHistory} selectedPromptObj={selectedPromptObj} />
        </motion.div>
    );
};

export default Hero;